# Live Auction API

An auction API where users create lots, place bids, and watch new bids arrive live over WebSockets.

Live: https://live-auction-nurislam.onrender.com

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

<!-- lab 34 instructions below -->

---

# Lab 34: Your API on Render

Today, in class. Deadline: **Thu 10.12, 23:59**. In lab 35 the same Render service moves to the lab 35 repository.

Until now your API lived on `127.0.0.1`: only your own computer could open it. Today it gets a real address, `https://<name>.onrender.com`, that works from any phone. On Render it runs on Linux, with a real Postgres database instead of the SQLite file.

| Part | What | Min |
|---|---|---|
| 0 | Bring your code | 5 |
| A | Ready for Postgres | 20 |
| B | `/health` says which code runs | 5 |
| C | Merge into `main` | 5 |
| D | A Postgres database on Render | 10 |
| E | The web service | 20 |
| F | Try it from your phone | 10 |

## 0. Bring your code (5 min)

- [ ] Clone this repository.
- [ ] Copy from the newest lab you finished (33, 32, 31 or 29): `app/`, `docs/`, `migrations/`, `alembic.ini`, `service.py`, `ARCHITECTURE.md`, `requirements.txt`, `pytest.ini`, `.env.example`, `.env`. From lab 32 or 33 also `locustfile.py` and `results/`.
- [ ] Do not copy `tests/`, `bench.py`, `conftest.py`, `make_admin.py`, `.gitignore`, `uploads/`, `.git`, `.venv` or `.db` files.
- [ ] Copy the top part of that lab's README over the first 3 lines of this one.
- [ ] `pytest`: everything passes. This repository has the tests of labs 20 to 29 and the new `test_17_deploy.py`; only test_17 fails now.
- [ ] `git add .`, `git commit -m "Lab NN code"` (your lab number), `git push`. Then `git switch -c deploy`.

## Part A. Ready for Postgres (20 min)

SQLite is one file next to your code. On Render the code and the database live on different machines, so the database is a server: Postgres. SQLAlchemy and Alembic talk to both; your models and migrations stay as they are. Only the address and the driver change.

- [ ] Add one line to `requirements.txt`: `psycopg[binary]`. Then `pip install -r requirements.txt`.

- [ ] Render gives the address as `postgresql://user:password@host/name`. SQLAlchemy needs the driver name in it: `postgresql+psycopg://...`. In `app/config.py`, inside `class Settings`, after the fields:

```python
from pydantic import field_validator


    @field_validator("database_url")
    @classmethod
    def use_psycopg(cls, url: str) -> str:
        """Render gives postgresql://... SQLAlchemy needs the driver name in it to use psycopg."""
        for start in ("postgres://", "postgresql://"):
            if url.startswith(start):
                return "postgresql+psycopg://" + url.removeprefix(start)
        return url
```

(The import goes at the top of the file, the method inside the class.)

- [ ] In `app/database.py`:

```python
engine = create_engine(settings.database_url, pool_pre_ping=True)   # check a connection before using it
```

- [ ] Make a file `.python-version` next to `requirements.txt` with one line: `3.14`. Render reads it and uses the same Python as you.

- [ ] `pytest tests/test_17_deploy.py -k "psycopg or driver or sqlite or checks or python"`: 6 passed

> **Почему SQLAlchemy не нужно переписывать.** Модели, `select(...)` и миграции Alembic не знают, какая база под ними. Это знает только адрес. `sqlite:///auction.db` значит «файл рядом», `postgresql+psycopg://...` значит «сервер Postgres через драйвер psycopg». Поменяли адрес в `.env`, и тот же код работает с другой базой.
>
> **Зачем `pool_pre_ping`.** Бесплатный Postgres закрывает соединения, которые долго молчат. Без этой настройки первый запрос после паузы получает 500. С ней SQLAlchemy сначала проверяет соединение и, если оно умерло, открывает новое.

## Part B. /health says which code runs (5 min)

Render tells your app which commit it runs, in the variable `RENDER_GIT_COMMIT`. Put it into `/health`: then you see at once whether your last push is online.

- [ ] In `app/main.py`, `import os` at the top, and add `"commit"` to what `/health` returns. For example, from lab 33:

```python
    return {"status": "ok", "redis": redis_state, "commit": os.environ.get("RENDER_GIT_COMMIT", "local")[:7]}
```

From lab 29, 31 or 32 there is no `redis` field: `{"status": "ok", "commit": ...}`.

- [ ] `pytest tests/test_17_deploy.py -k health`: 2 passed

## Part C. Merge into main (5 min)

Render will deploy the `main` branch.

- [ ] `git add .`, `git commit -m "Ready for Render"`, `git push -u origin deploy`.
- [ ] On GitHub: open a PR from `deploy`, read your own **Files changed**, merge.
- [ ] `git switch main`, `git pull`.

## Part D. A Postgres database on Render (10 min)

- [ ] Open https://render.com, **Get Started**, sign up with **GitHub** (the account that is in kilc-po25).
- [ ] **New**, **Postgres**. Name: `<your name>-db`. Region: **Frankfurt**. Plan: **Free**. Create. It takes a minute or two.
- [ ] On its page, under **Connections**, copy the **Internal Database URL**. Keep this tab open.

> **Internal и External.** Internal URL работает только внутри Render, между вашими сервисами в одном регионе. Ваш API будет ходить в базу по нему: быстрее и закрыто от интернета. External URL нужен, только чтобы подключиться к базе со своего компьютера. Поэтому база и сервис в одном регионе: Frankfurt.
>
> **В адресе базы есть пароль.** Это секрет, как `SECRET_KEY`. Он живёт только в настройках Render и в вашем `.env`, никогда в git и не в чате группы.

## Part E. The web service (20 min)

- [ ] **New**, **Web Service**. Source: **GitHub**. Choose `kilc-po25/backend-lab34-<your login>`. Not in the list? **Configure GitHub**, then ask the teacher.
- [ ] Fill in:

| Field | Value |
|---|---|
| Name | your service name, it becomes the address: `<name>.onrender.com` |
| Language | Python 3 |
| Branch | `main` |
| Region | Frankfurt (the same as the database) |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1` |
| Instance Type | Free |

- [ ] **Environment Variables**, add:
  - `DATABASE_URL`: the Internal Database URL from part D
  - `SECRET_KEY`: a new one, not the one from your `.env`. Make it: `python -c "import secrets; print(secrets.token_urlsafe(32))"`
  - `REDIS_URL`: only if you did lab 33 part F: your Key Value internal URL. Otherwise do not add it.
- [ ] **Advanced**, **Health Check Path**: `/health`.
- [ ] **Deploy Web Service**. Watch the log. You should see `Running upgrade  -> ...` lines from Alembic, then `Uvicorn running on http://0.0.0.0:10000`, then **Your service is live**.
- [ ] Open `https://<name>.onrender.com/health`. `commit` must be the first 7 characters of your last commit on GitHub.
- [ ] Add a line to the top part of this README: `Live: https://<name>.onrender.com`. Commit, push. Render deploys again by itself; when it is live, `/health` shows the new commit.

> **Что значит Start Command.** Две команды через `&&`: вторая запускается, только если первая прошла. Сначала Alembic создаёт таблицы в пустой базе Postgres (и при каждом следующем деплое добавляет новые миграции), потом стартует сервер. Если миграция упала, сервер не запускается, и Render оставляет работать старую версию.
>
> **`--host 0.0.0.0`.** `127.0.0.1` слушает только сам компьютер. `0.0.0.0` значит «принимать запросы снаружи». **`--port $PORT`**: порт выбирает Render (10000), а не вы. **`--workers 1`**: на бесплатном сервере мало памяти, и список WebSocket-подключений из lab 19 живёт в памяти одного процесса.
>
> **Deploy failed?** Читайте лог снизу вверх, до первой строки `Error`. Чаще всего: `ModuleNotFoundError` (пакета нет в `requirements.txt`), `SECRET_KEY field required` (не добавили переменную), `alembic ... failed` (миграция работает в SQLite, но не в Postgres: покажите учителю).

## Part F. Try it from your phone (10 min)

- [ ] Open `https://<name>.onrender.com/docs` on your phone. Sign up, log in with **Authorize**, make an item, make an action.
- [ ] Give your address to a classmate. They sign up on your API and make an action on your item.
- [ ] Wait 15 minutes without requests (start lab 35 meanwhile), then open `/health` again and time the answer.
- [ ] `pytest`: everything passes.

> **Бесплатный Render, что важно знать.**
> - Сервис засыпает после 15 минут без запросов. Первый запрос после сна ждёт около минуты. Перед защитой откройте свой адрес заранее.
> - Диск не сохраняется: после каждого деплоя папка `uploads/` пустая, аватары пропадают. Записи в Postgres остаются.
> - Бесплатная база живёт 30 дней, потом Render её удаляет. Для защиты в пятницу этого хватит.
> - `SECRET_KEY` на Render другой, поэтому токены с вашего компьютера там не работают. Так и должно быть.

## Hand in by Thu 10.12, 23:59

- [ ] `REPORT.md` filled in
- [ ] `pytest`: everything passes
- [ ] The `Live:` line in the top part of this README, and the address answers
