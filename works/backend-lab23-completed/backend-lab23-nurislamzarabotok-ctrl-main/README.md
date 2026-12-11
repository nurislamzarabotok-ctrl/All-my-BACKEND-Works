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

<!-- lab 23 instructions below -->

---

# Lab 23: Database migrations with Alembic

Two hours on your own, Wed 25.11, 14:00 to 15:50. Every change still goes through a branch and a PR, as in labs 21 and 22.

| Time | Part |
|---|---|
| 14:00 | A. Alembic, the first migration, no more `create_all` |
| 15:00 | B. A new column for users who already exist |

Before part A, open `migrations.html` from this repository in the browser and go through all the steps with the «Дальше» button.

> **Зачем это.** В lab 22 вы добавили правило CHECK, и ради него пришлось удалить файл базы со всеми данными. На настоящем сервере так нельзя: там живые пользователи. Миграция это маленький файл на Python, который меняет таблицы шаг за шагом и не теряет строки. Файлы миграций лежат в git, поэтому у всех в команде база меняется одинаково.

## 0. Bring your lab 22 code here

- [ ] Clone this repository.
- [ ] Copy from your lab 22 folder into it: `app/`, `tests/`, `docs/`, `service.py`, `ARCHITECTURE.md`, `requirements.txt`, `pytest.ini`, `.env.example`, `.env`.
- [ ] Do not copy `.git`, `.venv`, the `.db` file or `conftest.py`: this repository has a new `conftest.py`.
- [ ] Open your lab 22 `README.md`, copy the part above `<!-- lab 22 instructions below -->` and paste it over the first 3 lines of this README.
- [ ] Commit and push to `main`: `git add .`, `git commit -m "Lab 22 code"`, `git push`.

> **Не видно `.env`.** На macOS файлы с точкой в начале скрыты: в Finder нажмите Cmd+Shift+. (точка). `.env` в git не попадёт, `.gitignore` его не пускает. Он нужен только на вашем компьютере, чтобы приложение запускалось.

## Part A (14:00): the first migration

Branch: `git switch -c alembic`

- [ ] `pip install alembic` and add `alembic` to `requirements.txt`.
- [ ] Check that there is **no `.db` file** in the folder. If there is one, delete it.
- [ ] In `app/main.py`, delete the line `Base.metadata.create_all(engine)`. Then delete the imports that only that line used (`Base`, `engine`, `from app import models`).
- [ ] `alembic init migrations`. This makes `alembic.ini` and the folder `migrations/`.
- [ ] Replace everything in `migrations/env.py` with this:

```python
from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine

from app import models  # noqa: F401  (the tables must be known to Base.metadata)
from app.config import settings
from app.database import Base

if context.config.config_file_name:
    fileConfig(context.config.config_file_name, disable_existing_loggers=False)

engine = create_engine(settings.database_url)

with engine.connect() as connection:
    context.configure(
        connection=connection,
        target_metadata=Base.metadata,
        render_as_batch=True,      # SQLite cannot change a column in place: alembic copies the table
    )
    with context.begin_transaction():
        context.run_migrations()
```

- [ ] Make the first migration and read it:

```bash
alembic revision --autogenerate -m "create tables"
```

- [ ] Open the new file in `migrations/versions/`. Find `op.create_table` for every table in `app/models.py` and your CHECK rule from lab 22.
- [ ] Apply it, then check which migration the database is on:

```bash
alembic upgrade head
alembic current
```

- [ ] `fastapi dev app/main.py`. In Swagger UI, sign up **2 users**. You need them in part B.
- [ ] `pytest`: tests 1 to 6 pass. In `tests/test_7_migrations.py` 4 of 9 pass now; part B does the rest.
- [ ] Commit (with `alembic.ini` and `migrations/`), push, open a PR, pick your partner from `PAIRS.md` as the reviewer. Merge when they approve, or at 14:45 at the latest.

> **Что делает `--autogenerate`.** Alembic сравнивает классы в `app/models.py` с тем, что сейчас есть в базе, и пишет разницу в новый файл. Базы ещё нет, поэтому в файле создаются все таблицы. Это черновик: его надо прочитать. Если в папке остался старый `.db`, таблицы там уже есть, разницы нет, и миграция выйдет пустой. Поэтому сначала удаляем `.db`.
>
> **Что делает `upgrade head`.** `head` это последняя миграция. Alembic выполняет все миграции, которых ещё не было в этой базе, и записывает номер последней в таблицу `alembic_version`. `alembic current` показывает этот номер. По нему alembic в следующий раз знает, с какой миграции продолжать.
>
> **Зачем убрали `create_all`.** Теперь таблицы создаёт только alembic. Если оставить `create_all`, он создаст таблицы сам, и alembic о них не узнает: номера в `alembic_version` не будет.
>
> **Что такое `render_as_batch`.** SQLite не умеет менять столбец в готовой таблице. С этой настройкой alembic делает новую таблицу, копирует в неё строки и подменяет старую. Строки при этом не теряются.

## Part B (15:00): a new column for old users

Every service gets the same change: users get a `display_name`, the name other people see. A user who does not send one gets their `name`.

Branch: `git switch main`, `git pull`, `git switch -c display-name`

- [ ] `app/models.py`, class `User`: add `display_name: Mapped[str]`.
- [ ] `app/schemas.py`: in `UserIn` add `display_name: str | None = None`; in `UserOut` add `display_name: str`.
- [ ] In `POST /users`, create the user with `display_name=payload.display_name or payload.name`.
- [ ] Make the migration and try it:

```bash
alembic revision --autogenerate -m "add display_name"
alembic upgrade head
```

- [ ] You get `Cannot add a NOT NULL column with default value NULL`. This is expected. Nothing changed in the database: `alembic current` still shows the first migration.

> **Почему ошибка.** В таблице уже есть 2 пользователя. Новый столбец `display_name` по умолчанию пустой (NULL), а модель требует, чтобы пустых не было (NOT NULL). База не может выполнить оба требования сразу и отказывается.

- [ ] Open the new file in `migrations/versions/`. Replace the whole `upgrade()` function with three steps (leave `downgrade()` as it is):

```python
def upgrade() -> None:
    # 1. add the column, empty values allowed for now
    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(sa.Column("display_name", sa.String(), nullable=True))

    # 2. fill it in for the users who already exist
    op.execute("UPDATE users SET display_name = name")

    # 3. now every row has a value: forbid empty ones
    with op.batch_alter_table("users") as batch_op:
        batch_op.alter_column("display_name", existing_type=sa.String(), nullable=False)
```

- [ ] `alembic upgrade head`. Start the app, sign in as one of your 2 old users, open `GET /users/me`: `display_name` is the same as `name`.
- [ ] Go one migration back and forward again. Both must work:

```bash
alembic downgrade -1
alembic upgrade head
```

- [ ] `pytest`: everything passes, `test_7_migrations.py` 9 of 9.
- [ ] Commit, push, open a PR, pick your partner as the reviewer.

> **Три шага миграции.** Сначала столбец, где пустые значения разрешены. Потом `UPDATE` заполняет его у старых строк: это и есть миграция данных, не только схемы. И только когда пустых значений не осталось, столбцу ставится NOT NULL. Так меняют таблицы с живыми данными в любой базе, не только в SQLite.
>
> **Что делает `downgrade`.** Каждая миграция умеет и вперёд (`upgrade`), и назад (`downgrade`). `downgrade -1` отменяет последнюю: здесь удаляет столбец `display_name`. Пользователи при этом остаются. Это нужно, если новая версия оказалась сломанной и надо быстро вернуть старую.
>
> **Почему тесты не трогают вашу базу.** Тесты миграций каждый раз создают пустую базу во временной папке и гоняют на ней `upgrade` и `downgrade`. Ваш `.db` они не видят.

## Review (both PRs)

Check your partner's PRs with this list and leave at least one comment:

- [ ] `alembic.ini` and `migrations/versions/` are in the PR, no `.db` file
- [ ] No `create_all` left in `app/`
- [ ] The first migration has `create_table` for every model and the CHECK rule
- [ ] The `display_name` migration has the three steps, and `downgrade()` drops the column
- [ ] Clone the branch, `alembic upgrade head`, `pytest`: all pass

## Hand in by 15:50

- [ ] `alembic` and `display-name` PRs merged, each with a review from your partner
- [ ] A review with at least one comment on each of your partner's PRs
- [ ] `pytest`: all tests pass on `main`
- [ ] `REPORT.md` filled in
