# Live Auction API

An auction API where users create lots, place bids, and watch new bids arrive live over WebSockets.

## How to run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
fastapi dev app/main.py
```

Run tests:

```bash
pytest
```

<!-- lab 22 instructions below -->

---

# Lab 22: Settings, code review and conflicts

Four hours on your own, Tue 24.11, 13:00 to 16:50. You keep working through branches and pull requests, as in lab 21.

| Time | Part |
|---|---|
| 13:00 | A. Settings from `.env`, README |
| 14:00 | B. Code review with your partner |
| 15:00 | C. Rules in the database, one 409 for every conflict |
| 16:00 | D. Second review, fixes, `REPORT.md` |

Your partner is in `PAIRS.md`. You can see each other's lab 22 repository.

## 0. Bring your lab 21 code here

- [ ] Clone this repository.
- [ ] Copy from your lab 21 folder into it: `app/`, `tests/`, `docs/`, `service.py`, `ARCHITECTURE.md`, `requirements.txt`, `pytest.ini`. Do not copy `.git`, `.venv`, `.db` or `README.md`.
- [ ] `tests/` already has `test_5_config.py` and `test_6_conflicts.py`. Copying your `tests/` folder adds your old files next to them; nothing gets replaced.
- [ ] Commit and push to `main`: `git add .`, `git commit -m "Lab 21 code"`, `git push`.

> **Что берём из lab 21.** Те же папки, что вы переносили в прошлый раз. `README.md` не копируйте: в этом репозитории он свой, верхнюю часть вы напишете сами в части A. Папку `.git` не трогайте, как и в lab 21.

## Part A (13:00): settings from `.env`

Branch: `git switch -c settings`

- [ ] `pip install pydantic-settings` and add `pydantic-settings` to `requirements.txt`.
- [ ] Create `app/config.py`:

```python
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "My API"
    database_url: str = "sqlite:///app.db"
    secret_key: str                       # no default: the app does not start without it
    access_token_minutes: int = 30


settings = Settings()
```

- [ ] `app/database.py`: `create_engine(settings.database_url)` instead of the address written in the code.
- [ ] `app/security.py`: delete `SECRET_KEY = ...`, `ACCESS_TOKEN_MINUTES = ...` and `import os`. Use `settings.secret_key` in `jwt.encode` and `jwt.decode`, and `settings.access_token_minutes` for the token time.
- [ ] `app/main.py`: `FastAPI(title=settings.app_name)`.
- [ ] Create `.env` (your real values, never committed) and `.env.example` (the same keys with example values, committed):

```
APP_NAME="Live auction API"
DATABASE_URL=sqlite:///auction.db
SECRET_KEY=change-me-to-a-long-random-string-0123456789
ACCESS_TOKEN_MINUTES=30
```

- [ ] Check that `.gitignore` has the line `.env`.
- [ ] Write the top of `README.md`, above the line `<!-- lab 22 instructions below -->`: the service in one sentence, then **How to run** with the exact commands: venv, `pip install -r requirements.txt`, copy `.env.example` to `.env`, `fastapi dev app/main.py`, `pytest`.
- [ ] `pytest tests/test_5_config.py`: 11 passed. Then all tests: `pytest`.
- [ ] Commit, `git push -u origin settings`, open a PR. **Do not merge it yet.** In the PR, click **Reviewers** and pick your partner.

> **Зачем это.** Сейчас ключ подписи токенов и адрес базы написаны прямо в коде, и любой, кто видит репозиторий, видит ключ. Настройки выносят в файл `.env`, который в git не попадает. В репозиторий кладут только `.env.example`: те же ключи, но с примерными значениями, чтобы другой человек знал, что заполнить.
>
> **Что делает `BaseSettings`.** Каждое поле класса ищется по имени: `secret_key` берётся из переменной `SECRET_KEY`. Сначала из переменных окружения, потом из файла `.env`, потом из значения по умолчанию. У `secret_key` значения по умолчанию нет, поэтому без `.env` приложение не запустится и скажет `Field required`. Так и задумано.
>
> **Почему тесты не трогают вашу базу.** Файл `conftest.py` в корне задаёт свои `DATABASE_URL` и `SECRET_KEY` как переменные окружения. Они важнее `.env`, поэтому тесты работают с отдельным `test.db`, который каждый раз создаётся заново.

## Part B (14:00): code review

You are the **reviewer** of your partner's PR, and your partner reviews yours.

- [ ] Open your partner's repository, tab **Pull requests**, their `settings` PR.
- [ ] Clone their repository into a new folder and follow **only their README**. Does the app start? Do the tests pass?
- [ ] Go through **Files changed** with this checklist. Click a line number to leave a comment on that line.
  - [ ] No real key or password in the diff
  - [ ] `.env` is not in the diff, `.env.example` is
  - [ ] `.env.example` has all four keys
  - [ ] The README commands work as written, in that order
  - [ ] No `os.getenv`, no key or database address left in `app/`
  - [ ] No debug prints, no commented-out old code
- [ ] Click **Review changes**: **Request changes** with at least one comment, or **Approve** if everything is right.
- [ ] Then, as the **author**: fix your PR by your partner's comments (commit and push to the same branch: the PR updates itself), answer each comment, and merge when your partner approves.

> **Как это выглядит.** Вы не меняете чужой код: доступ у вас только на чтение. Ваша работа это комментарии. Хороший комментарий говорит, что не так и почему: «в `.env.example` нет `ACCESS_TOKEN_MINUTES`, без него не видно, что время токена настраивается». Плохой: «переделай».
>
> **Партнёра нет на занятии.** Попросите проверить любого, кто уже закончил свою проверку, и напишите его имя в `REPORT.md`. Если никого нет, пройдите чек-лист по своему PR сами и оставьте ответы комментарием в PR.
>
> **Не видите репозиторий партнёра.** Проверьте приглашение на github.com/notifications или в почте: доступ к чужому репозиторию даётся приглашением, его надо принять.

## Part C (15:00): rules in the database, one 409

Branch: start from a fresh `main` (`git switch main`, `git pull`, `git switch -c conflicts`).

- [ ] In `app/models.py`, add a CHECK rule to your actions table. Give it a name:

```python
from sqlalchemy import CheckConstraint, ForeignKey

class Bid(Base):
    __tablename__ = "bids"
    __table_args__ = (CheckConstraint("amount > 0", name="bid_amount_positive"),)
```

| Service | Rule |
|---|---|
| Live auction | `"amount > 0"` |
| Food order tracker | `"length(status) > 0"` |
| Clinic queue | `"length(note) > 0"` |
| Live poll | `"length(choice) > 0"` |

- [ ] Delete your old `.db` file and start the app again, so the table is made with the new rule.
- [ ] In `app/main.py`, add one handler for every database conflict:

```python
from fastapi import Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError


@app.exception_handler(IntegrityError)
async def integrity_error(request: Request, exc: IntegrityError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": "Conflict with existing data"})
```

- [ ] In `POST /users`, remove your own check for a taken name (`try`/`except IntegrityError`, or a `select` before the insert). Just `session.add(user)` and `session.commit()`: a taken name now goes to the handler.
- [ ] `pytest tests/test_6_conflicts.py`: 5 passed. Then all tests: `pytest`.
- [ ] Commit, push, open a PR, pick your partner as the reviewer. Do not merge yet.

> **Зачем правила в базе.** Pydantic проверяет только то, что пришло через API. Правило `CHECK` и `UNIQUE` в самой базе срабатывает всегда, даже если строку вставили в обход API или с ошибкой в коде. Если правило нарушено, SQLAlchemy бросает `IntegrityError`.
>
> **Зачем один обработчик.** Раньше каждый маршрут ловил `IntegrityError` сам. Теперь это делает одно место в `main.py`: любой конфликт с данными в любом маршруте превращается в ответ 409. Сессия при этом откатывается сама: `get_db` закрывает её через `with`, а закрытие отменяет всё незакоммиченное (это и есть rollback).
>
> **Почему надо удалить `.db`.** `create_all` создаёт только таблицы, которых ещё нет. Уже существующую таблицу он не меняет, и новое правило в неё не попадёт. Менять готовые таблицы без потери данных умеют миграции, это отдельная тема. Сейчас просто удалите файл базы.

## Part D (16:00): second review and report

- [ ] Review your partner's `conflicts` PR with this checklist:
  - [ ] The CHECK rule matches the table above and has a name
  - [ ] Delete the `.db`, start the app: no errors
  - [ ] Two `POST /users` with the same name: the second is 409 in Swagger UI
  - [ ] `POST /users` has no `try` and no `select` for the name
  - [ ] `pytest`: everything passes
- [ ] Fix your own `conflicts` PR by the comments and merge when approved.
- [ ] Fill in `REPORT.md`, commit it to `main`, push.

## Hand in by 16:50

- [ ] `settings` and `conflicts` PRs merged, each with a review from your partner
- [ ] Your reviews on both of your partner's PRs, with at least one comment each
- [ ] `pytest`: all tests pass on `main`
- [ ] `REPORT.md` filled in

## Extra: if you finish early

Optional, only after everything above is merged. Each extra is a new small PR, reviewed by your partner like the others. `pytest tests/test_6_extra.py` checks them; a test is skipped until you start its task.

**Extra 1: a page size cap.** Branch `page-size`.

- [ ] Add `max_page_size: int = 50` to `Settings`, and `MAX_PAGE_SIZE=50` to `.env` and `.env.example`.
- [ ] In `GET /items`, use `min(limit, settings.max_page_size)` instead of `limit`. A client that asks for `limit=1000` gets at most 50 rows, not an error.
- [ ] Try it: set `MAX_PAGE_SIZE=2` in `.env`, restart, `GET /items?limit=100` in Swagger UI gives 2 rows. Set it back to 50.

> **Зачем это.** Без ограничения клиент может попросить `limit=1000000` и заставить сервер читать всю таблицу. Число 50 не зашито в код: его меняют в `.env`, не трогая код. Именно для этого в части A появились настройки.

**Extra 2: a second CHECK rule.** Branch `items-check`.

- [ ] Add a named `CheckConstraint` to your items table:

| Service | Rule |
|---|---|
| Live auction | `"start_price > 0"` |
| Food order tracker | `"length(address) > 0"` |
| Clinic queue | `"room > 0"` |
| Live poll | `"length(question) > 0"` |

- [ ] Delete the `.db` file, start the app, `pytest`.

> **Подсказка.** Это то же самое, что в части C, только для другой таблицы. Если в `__table_args__` уже есть правило, второе добавляется через запятую внутри скобок.
