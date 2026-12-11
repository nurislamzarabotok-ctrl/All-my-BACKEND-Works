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

<!-- lab 29 instructions below -->

---

# Lab 29: Background tasks and rate limits

Homework. Deadline: **Tue 08.12, 23:59**, the same as lab 28. Do lab 28 first.

Some work is slow, and the client does not need to wait for it: the server answers first and does it after. Some requests come too often: from a bot guessing passwords, or from a script that sends a thousand actions. The server says 429 and tells the client how long to wait.

## 0. Bring your lab 28 code here (5 min)

- [ ] Clone this repository.
- [ ] Copy from your lab 28 folder: `app/`, `docs/`, `migrations/`, `alembic.ini`, `service.py`, `ARCHITECTURE.md`, `requirements.txt`, `pytest.ini`, `.env.example`, `.env`.
- [ ] Do not copy `tests/`, `bench.py`, `conftest.py`, `make_admin.py`, `.gitignore`, `uploads/`, `.git`, `.venv` or `.db` files.
- [ ] Copy the top part of your lab 28 README over the first 3 lines of this one.
- [ ] Add a line `pillow` to `requirements.txt`, then `pip install -r requirements.txt`.
- [ ] `git add .`, `git commit -m "Lab 28 code"`, `git push`. Then `git switch -c background`.

## Part A. A small avatar, made after the answer (25 min)

A list of 50 users with full-size photos is slow to load. So the server also keeps a small copy, 64 x 64.

- [ ] Make a new file `app/tasks.py`:

```python
"""Work that runs after the answer has gone to the client (BackgroundTasks)."""
from pathlib import Path

from PIL import Image

SMALL = (64, 64)


def small_path(path: Path) -> Path:
    """uploads/avatars/abc.png -> uploads/avatars/abc-small.png"""
    return path.with_name(f"{path.stem}-small{path.suffix}")


def make_thumbnail(path: Path) -> None:
    try:
        with Image.open(path) as image:
            image.thumbnail(SMALL)          # keeps the shape: 300 x 200 becomes 64 x 43
            image.save(small_path(path))
    except OSError:
        # Starts like a picture, but the rest is broken. The client got 200 long ago,
        # so there is nobody to tell: no small copy, ?size=small gives the full file.
        print(f"thumbnail failed: {path.name}")
```

- [ ] In `app/routers/users.py`, `upload_avatar` gets one more parameter, `tasks: BackgroundTasks`, and three changes at the end:

```python
def upload_avatar(file: UploadFile, session: SessionDep, user: CurrentUser, tasks: BackgroundTasks):
    ...
    if user.avatar:
        (avatar_dir() / user.avatar).unlink(missing_ok=True)
        small_path(avatar_dir() / user.avatar).unlink(missing_ok=True)      # new
    user.avatar = name
    tasks.add_task(make_thumbnail, avatar_dir() / name)                     # new: runs after the answer is sent
    session.commit()
    ...
```

- [ ] `get_avatar` gets a `size`:

```python
@router.get("/{user_id}/avatar")
def get_avatar(user_id: int, session: SessionDep, viewer: CurrentUser, size: Literal["full", "small"] = "full"):
    owner = session.get(User, user_id)
    if owner is None or not owner.avatar:
        raise HTTPException(404, "No avatar")
    path = avatar_dir() / owner.avatar
    if size == "small" and small_path(path).exists():      # not made yet: give the full one
        path = small_path(path)
    return FileResponse(path)
```

Imports: `from typing import Literal`, `BackgroundTasks` from `fastapi`, `make_thumbnail` and `small_path` from `app.tasks`.

- [ ] `pytest tests/test_13_background_limits.py -k "avatar or size"`: 3 passed

> **Что делает `BackgroundTasks`.** `tasks.add_task(функция, аргументы)` ничего не запускает сразу. FastAPI сначала отправляет ответ клиенту, а потом вызывает функцию. Клиент получает 200 и не ждёт, пока Pillow уменьшает картинку.
>
> **Почему `try` и `print`.** Когда задача работает, ответ уже ушёл. Ошибку в фоновой задаче клиент не увидит, а сервер увидит только в своём логе. Поэтому задача сама решает, что делать, если что-то сломалось.

## Part B. Notifications (25 min)

When someone makes an action on your item (a bid on your lot, a vote in your poll, an update on your order, a ticket in your queue), you get a notification.

- [ ] In `app/models.py`:

```python
class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)     # who will read it
    text: Mapped[str]
```

- [ ] `alembic revision --autogenerate -m "add notifications"`, `alembic upgrade head`.

- [ ] In `app/schemas.py`:

```python
class NotificationOut(BaseModel):
    id: int
    text: str
```

- [ ] In `app/tasks.py`, one more function:

```python
from app.database import SessionLocal
from app.models import Notification


def notify(user_id: int, text: str) -> None:
    # The request's session is already closed when this runs: open a new one.
    with SessionLocal() as session:
        session.add(Notification(user_id=user_id, text=text))
        session.commit()
```

- [ ] In your router for items, the route that creates an action gets `tasks: BackgroundTasks` and two lines before `return`. The auction version, use your own names:

```python
@router.post("/{lot_id}/bids", response_model=BidOut, status_code=201)
def create_bid(lot_id: int, payload: BidIn, session: SessionDep, user: CurrentUser, tasks: BackgroundTasks):
    lot = find_lot(session, lot_id)
    ...
    if lot.owner_id != user.id:
        tasks.add_task(notify, lot.owner_id, f"{user.name} bid {bid.amount} on {lot.title}")
    return bid_out(bid)
```

The text must have the name of the user who did it. The rest is up to you: `"aida voted plov in Pizza or plov?"`, `"aida added a ticket to Dentist"`.

- [ ] In `app/routers/users.py`, a route to read them, newest first:

```python
@router.get("/me/notifications", response_model=list[NotificationOut])
def my_notifications(session: SessionDep, user: CurrentUser):
    stmt = select(Notification).where(Notification.user_id == user.id).order_by(Notification.id.desc())
    return session.scalars(stmt).all()
```

- [ ] `pytest tests/test_13_background_limits.py -k "notification"`: 5 passed

> **Почему новая сессия в `notify`.** Сессия запроса (`SessionDep`) закрывается вместе с запросом, до того как запустится фоновая задача. Поэтому задаче передают только простые значения (`lot.owner_id`, текст), а не объекты из базы, и она открывает свою сессию.
>
> **Почему не уведомляем самого себя.** Вы и так знаете, что сделали ставку на свой лот.

## Part C. A rate limiter (15 min)

- [ ] In `app/config.py` (and `.env.example`: `LOGIN_ATTEMPTS=5`, `ACTIONS_PER_MINUTE=30`):

```python
    login_attempts: int = 5               # failed logins per minute for one name from one address
    actions_per_minute: int = 30          # new actions per minute for one user
```

- [ ] Make a new file `app/limits.py`:

```python
"""Rate limits kept in memory: a list of hit times for every key."""
import math
import time
from collections import defaultdict, deque

from app.config import settings


class RateLimiter:
    """At most `times` hits for one key in any `seconds` window."""

    def __init__(self, times: int, seconds: float):
        self.times = times
        self.seconds = seconds
        self.hits: dict[str, deque[float]] = defaultdict(deque)

    def wait(self, key: str) -> int:
        """0 if the key may go on, else how many seconds to wait."""
        now = time.monotonic()
        hits = self.hits[key]
        while hits and hits[0] <= now - self.seconds:      # forget hits older than the window
            hits.popleft()
        if len(hits) < self.times:
            return 0
        return math.ceil(hits[0] + self.seconds - now)

    def hit(self, key: str) -> None:
        self.hits[key].append(time.monotonic())

    def reset(self, key: str) -> None:
        self.hits.pop(key, None)


login_limiter = RateLimiter(settings.login_attempts, 60)
action_limiter = RateLimiter(settings.actions_per_minute, 60)
```

- [ ] `pytest tests/test_13_background_limits.py -k "window"`: 1 passed

> **Как это работает.** Для каждого ключа (например, `"user:7"`) хранится очередь времён. Перед запросом выбрасываем всё, что старше 60 секунд, и считаем, сколько осталось. Если уже 30, ждать надо, пока не «выпадет» самое старое: это и есть `Retry-After`.
>
> **`time.monotonic()`, а не `time.time()`.** Часы компьютера можно перевести назад. `monotonic` только растёт, поэтому окно не сломается.

## Part D. Lock the login after 5 failures (15 min)

- [ ] In `app/routers/auth.py`, `login` gets `request: Request` and the limiter:

```python
@router.post("/token", response_model=Token)
def login(request: Request, form: Annotated[OAuth2PasswordRequestForm, Depends()], session: SessionDep):
    key = f"{request.client.host}:{form.username}"      # one address trying one name
    wait = login_limiter.wait(key)
    if wait:
        raise HTTPException(429, f"Too many failed logins, try again in {wait} s", headers={"Retry-After": str(wait)})
    user = session.scalar(select(User).where(User.name == form.username))
    if user is None or not verify_password(form.password, user.password_hash):
        login_limiter.hit(key)                          # only failed logins count
        raise HTTPException(401, "Incorrect username or password", headers={"WWW-Authenticate": "Bearer"})
    login_limiter.reset(key)
    return new_pair(session, user)
```

Imports: `Request` from `fastapi`, `login_limiter` from `app.limits`.

- [ ] `pytest tests/test_13_background_limits.py -k "login or locked or per_name"`: 4 passed

> **Почему 429 даже с правильным паролем.** Иначе бот перебирал бы пароли дальше: на неверный получал бы 429, а на верный 200, и сразу узнал бы пароль. Пока блокировка не прошла, ответ один и тот же.
>
> **Почему ключ из адреса и имени.** Только по имени: любой может запереть чужой аккаунт, набрав 5 неверных паролей. Только по адресу: в колледже весь класс выходит в интернет с одного адреса, и один ученик запер бы всех.

## Part E. Actions per minute (10 min)

- [ ] In `app/deps.py`, at the end:

```python
def limit_actions(user: CurrentUser) -> User:
    key = f"user:{user.id}"
    wait = action_limiter.wait(key)
    if wait:
        raise HTTPException(429, "Too many requests, slow down", headers={"Retry-After": str(wait)})
    action_limiter.hit(key)
    return user


LimitedUser = Annotated[User, Depends(limit_actions)]
```

Import: `from app.limits import action_limiter`.

- [ ] In the route that creates an action, change `user: CurrentUser` to `user: LimitedUser` (and import `LimitedUser`). That is all: the check runs before the route.

- [ ] `pytest tests/test_13_background_limits.py`: 15 passed
- [ ] `pytest`: everything passes

> **Только на запись.** Чтение (`GET`) не ограничиваем: оно дешёвое. Ограничиваем то, что пишет в базу и рассылает уведомления.
>
> **Где живёт счётчик.** В памяти процесса. Перезапустили сервер, и счётчики обнулились. Для учебного сервера на одном процессе этого хватает.

## Try it in /docs (10 min)

- [ ] Log in 6 times with a wrong password in `POST /auth/token`. Look at the 6th answer: the status and the `retry-after` header.
- [ ] Sign up a second user, make an action on your first user's item, then read `GET /users/me/notifications` as the first user.
- [ ] Upload a big photo (a phone photo, under 1 MB) and open `avatar_url?size=small` in Bruno.

## Hand in by Tue 08.12, 23:59

- [ ] `REPORT.md` filled in
- [ ] `pytest`: everything passes
- [ ] Commit, push, open a PR from `background`, read your own **Files changed**, merge
