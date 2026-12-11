# Live Auction API

An auction API where users create lots, place bids, and watch new bids arrive live over WebSockets.

## How to run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
alembic upgrade head
fastapi dev app/main.py
```

Run tests:

```bash
pytest
```

<!-- lab 33 instructions below -->

---

# Lab 33: Redis cache and shared limits

Homework. Deadline: **Fri 11.12, 23:59**. Do labs 31 and 32 first.

Redis is a server that keeps keys and values in memory. Two jobs for it here. A **cache**: the answer to a popular GET is kept in Redis for 60 seconds, so the database is not asked again. And **shared counters**: in lab 32 you saw that with 4 processes each one has its own `login_limiter`. In Redis, all processes see the same counts.

On your PC there is no Redis server, and you do not need one: `fakeredis` is a Redis that lives inside your Python process. On Render you use a real one.

## 0. Bring your lab 32 code here (5 min)

- [ ] Clone this repository.
- [ ] Copy from your lab 32 folder: `app/`, `docs/`, `migrations/`, `alembic.ini`, `service.py`, `ARCHITECTURE.md`, `requirements.txt`, `pytest.ini`, `.env.example`, `.env`, `locustfile.py`, `results/`.
- [ ] Do not copy `tests/`, `bench.py`, `conftest.py`, `make_admin.py`, `.gitignore`, `uploads/`, `.git`, `.venv` or `.db` files.
- [ ] Copy the top part of your lab 32 README over the first 3 lines of this one.
- [ ] Add two lines to `requirements.txt`: `redis` and `fakeredis`. Then `pip install -r requirements.txt`.
- [ ] `git add .`, `git commit -m "Lab 32 code"`, `git push`. Then `git switch -c redis`.

The examples are for the auction: `lots` and `bids`. Use your words from `service.py`. The tests look for the keys `<ITEMS>:<id>` and `<ITEMS>:<id>:<ACTIONS>`, for example `polls:7` and `polls:7:votes`.

## Part A. Connect (15 min)

- [ ] In `app/config.py` (and in `.env.example`: `REDIS_URL=` and `CACHE_SECONDS=60`):

```python
    redis_url: str = ""                   # empty: fakeredis inside the process
    cache_seconds: int = 60               # how long a cached answer lives
```

- [ ] Make a new file `app/cache.py`:

```python
"""One Redis client for the whole app.

REDIS_URL set (on Render): a real Redis server, shared by every process.
REDIS_URL empty (your PC, the tests): fakeredis, a Redis that lives inside this Python process.
"""
import redis

from app.config import settings


def connect() -> redis.Redis:
    if settings.redis_url:
        return redis.Redis.from_url(settings.redis_url, decode_responses=True)
    from fakeredis import FakeRedis

    return FakeRedis(decode_responses=True)


cache = connect()
```

- [ ] In `app/main.py`, `/health` reports Redis too:

```python
import redis

from app.cache import cache


@app.get("/health", tags=["health"])
def health() -> dict:
    """200 while the server runs. `redis` says if the cache answers. Render and uptime checkers call it."""
    try:
        cache.ping()
        redis_state = "ok"
    except redis.RedisError:
        redis_state = "down"
    return {"status": "ok", "redis": redis_state}
```

- [ ] `pytest tests/test_16_redis.py -k "answers or health"`: 2 passed

> **`decode_responses=True`.** Redis хранит байты. С этим флагом клиент сам превращает их в строки `str`, и не нужно писать `.decode()` после каждого `get`.

## Part B. Cache one item (20 min)

- [ ] In your items router (`app/routers/lots.py` for the auction):

```python
from fastapi import Response

from app.cache import cache
from app.config import settings


@router.get("/{lot_id}", response_model=LotOut, responses={404: {"description": "No lot with this id"}})
def get_lot(lot_id: int, session: SessionDep, response: Response):
    """One lot. Cached for 60 s; the `X-Cache` header says HIT or MISS."""
    key = f"lots:{lot_id}"
    cached = cache.get(key)
    if cached is not None:
        response.headers["X-Cache"] = "HIT"
        return LotOut.model_validate_json(cached)
    lot = lot_out(find_lot(session, lot_id))
    cache.set(key, lot.model_dump_json(), ex=settings.cache_seconds)
    response.headers["X-Cache"] = "MISS"
    return lot
```

- [ ] `pytest tests/test_16_redis.py -k "item_ or database or 404"`: 4 passed. Old tests that change an item fail until part C: they read the stale copy.

> **Как это работает.** Сначала спрашиваем Redis. Есть ответ (HIT): отдаём его, базу не трогаем вообще, тест `test_hit_does_not_touch_the_database` это проверяет. Нет ответа (MISS): читаем базу, кладём ответ в Redis на 60 секунд и отдаём. Это называется cache-aside.
>
> **Почему `ex=60`.** Ключ с временем жизни (TTL) Redis удалит сам. Даже если вы где-то забыли сбросить кэш, неверный ответ проживёт не дольше минуты.
>
> **404 не кэшируем.** `find_lot` бросает исключение до `cache.set`, поэтому в кэш попадают только настоящие лоты.

## Part C. Forget on change (15 min)

A cached answer is a copy. When the item changes, the copy is wrong. Delete it, and the next GET reads the database again.

- [ ] In the same router, a helper:

```python
def forget(lot_id: int) -> None:
    """The lot changed: drop its cached answers. The next GET reads the database again."""
    cache.delete(f"lots:{lot_id}", f"lots:{lot_id}:bids")
```

- [ ] Call `forget(lot_id)` after `session.commit()` in PATCH, in DELETE and in the POST that makes an action.

- [ ] `pytest tests/test_16_redis.py -k "forgets"`: 4 passed. The WebSocket test passes for now because the list is not cached yet; it starts to matter in part D.

> **Самая трудная часть кэша.** Не положить в кэш, а вовремя удалить. Каждое место, где данные меняются, должно сбросить кэш. Забыли одно, и пользователи 60 секунд видят старое.

## Part D. Cache the list of actions (15 min)

- [ ] The list route, the same way. A list is not one model, so use `json`:

```python
import json


@router.get("/{lot_id}/bids", response_model=list[BidOut], responses={404: {"description": "No lot with this id"}})
def list_bids(lot_id: int, session: SessionDep, response: Response):
    """Bids on a lot, oldest first. Cached like the lot."""
    key = f"lots:{lot_id}:bids"
    cached = cache.get(key)
    if cached is not None:
        response.headers["X-Cache"] = "HIT"
        return json.loads(cached)
    find_lot(session, lot_id)
    stmt = select(Bid).options(selectinload(Bid.author)).where(Bid.lot_id == lot_id).order_by(Bid.id)
    bids = [bid_out(bid).model_dump() for bid in session.scalars(stmt)]
    cache.set(key, json.dumps(bids), ex=settings.cache_seconds)
    response.headers["X-Cache"] = "MISS"
    return bids
```

- [ ] Run `pytest tests/test_16_redis.py -k "websocket"`. It fails: an action from the WebSocket room does not forget the list. Fix it: in `app/routers/ws.py`, `from app.routers.lots import forget`, and call `forget(lot_id)` after the commit there too.

- [ ] `pytest tests/test_16_redis.py -k "actions or forgets"`: 5 passed

## Part E. Limits in Redis (20 min)

- [ ] Replace `app/limits.py`. The class keeps its three methods, so `auth.py` and `deps.py` do not change:

```python
"""Rate limits kept in Redis, so every server process sees the same counts."""
import math
import time
from uuid import uuid4

from app.cache import cache
from app.config import settings


class RateLimiter:
    """At most `times` hits for one key in any `seconds` window.

    Each key is a sorted set in Redis: members are hits, scores are their times.
    """

    def __init__(self, times: int, seconds: float, name: str = "default"):
        self.times = times
        self.seconds = seconds
        self.name = name

    def _key(self, key: str) -> str:
        return f"limit:{self.name}:{key}"

    def wait(self, key: str) -> int:
        """0 if the key may go on, else how many seconds to wait."""
        k, now = self._key(key), time.time()
        cache.zremrangebyscore(k, 0, now - self.seconds)          # forget hits older than the window
        if cache.zcard(k) < self.times:
            return 0
        oldest = cache.zrange(k, 0, 0, withscores=True)[0][1]
        return math.ceil(oldest + self.seconds - now)

    def hit(self, key: str) -> None:
        k = self._key(key)
        cache.zadd(k, {uuid4().hex: time.time()})
        cache.pexpire(k, math.ceil(self.seconds * 1000))          # Redis deletes the key when nobody hits it

    def reset(self, key: str) -> None:
        cache.delete(self._key(key))


login_limiter = RateLimiter(settings.login_attempts, 60, name="login")
action_limiter = RateLimiter(settings.actions_per_minute, 60, name="action")
```

- [ ] `pytest tests/test_16_redis.py`: 14 passed
- [ ] `pytest`: everything passes, the lab 29 limit tests too

> **Что поменялось.** Раньше очередь времён лежала в словаре Python, теперь в Redis: отсортированное множество (sorted set), где оценка каждого элемента это время. `zremrangebyscore` выбрасывает старые, `zcard` считает оставшиеся. Логика та же, что в lab 29, но память общая для всех процессов и не пропадает при перезапуске сервера.
>
> **`time.time()`, а не `time.monotonic()`.** `monotonic` у каждого процесса свой, сравнивать их между процессами нельзя. Время на часах одно на всех.

## Part F. A real Redis on Render (15 min)

Your API from this week's lessons is on Render. Give it a real Redis:

- [ ] Render dashboard: **New**, **Key Value**. Plan **Free**, the same region as your web service. Create it.
- [ ] On its page, copy the **Internal** URL (`redis://red-...:6379`). Internal: only your Render services can reach it, nobody on the internet.
- [ ] Your web service, **Environment**: add `REDIS_URL` with that URL. Save; Render redeploys.
- [ ] Merge this lab into the branch Render deploys. Open `https://<your-app>.onrender.com/health`: `"redis": "ok"`.
- [ ] Open one item twice in Bruno and look at the `X-Cache` header.

> **Бесплатный Redis на Render** хранит данные только в памяти: перезапуск стирает всё. Для кэша и счётчиков это не страшно: кэш заполнится заново, счётчики начнут с нуля. Хранить там то, что нельзя потерять, нельзя.

## Part G, optional. Locust again

- [ ] Run A from lab 32 again (`Visitor`, 50 users), `--csv results/e`. Compare `/[id]` lines with run A in `REPORT.md`.

## Hand in by Fri 11.12, 23:59

- [ ] `REPORT.md` filled in
- [ ] `pytest`: everything passes
- [ ] Commit, push, open a PR from `redis`, read your own **Files changed**, merge
