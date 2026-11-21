# Lab 11: Users and rooms in chat.db

The chat API from lab 08 keeps users and rooms in Python lists, so every restart empties it. Lab 10 put the same data into SQLite, but by hand, with SQL strings and tuples.

Today you connect the two with **SQLAlchemy**. A model class describes each table, a session reads and writes the rows, and the routes get the session through `Depends`. The API answers exactly as in lab 08, and the data is still there after a restart.

This repository has only `/users` and `/rooms`. The deck is `backend-32-sqlalchemy-models-session` (PDF in the group chat).

If you are stuck for more than five minutes:

1. Read [Troubleshooting](#troubleshooting).
2. Open the deck slide that the TODO names.
3. Ask your neighbour.
4. Write down where you stopped in `REPORT.md`, and go on.

**In class: M1 and M2 in the first 20 minutes, M3 in the next 10.** Commit after each milestone.

## Run it

macOS / Linux:

```bash
git clone https://github.com/kilc-po25/backend-lab11-YOUR-USERNAME.git
cd backend-lab11-YOUR-USERNAME
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows PowerShell:

```powershell
git clone https://github.com/kilc-po25/backend-lab11-YOUR-USERNAME.git
cd backend-lab11-YOUR-USERNAME
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

The server, once M2 works:

```bash
fastapi dev app/main.py
```

`pytest` uses its own database, `test.db`, emptied before every test. It never touches `chat.db`. At the start: `3 errors` (there is no `Base` yet).

| File | Its job | Milestone |
|---|---|---|
| `app/database.py` | engine, `SessionLocal`, `Base` | M1 |
| `app/models.py` | the models `User` and `Room` | M1 |
| `app/deps.py` | `get_db` and `SessionDep` | M2 |
| `app/routers/rooms.py` | `/rooms` on the session | M2 |
| `app/routers/users.py` | `/users` on the session, 409 for a taken name | M3 |
| `app/main.py` | the app, `create_all`, the handlers | do not change |
| `app/schemas.py`, `app/errors.py` | as in lab 08, plus `UserOut` and `RoomOut` | do not change |
| `tests/` | the checks | do not change |
| `bruno/` | 10 requests | do not change |

## M1: the models (deck slides 5 to 9)

Write `app/database.py` from slide 5 and the two models in `app/models.py` from slide 6:

- `User`: table `users`, `id` the primary key, `name` text and unique.
- `Room`: table `rooms`, `id` the primary key, `title` text.

`pytest`: `5 passed, 2 errors`. The five are `tests/test_models.py`: they use the session directly, as on slides 8 and 9. The two errors are the API tests, which need `deps.py`.

## M2: the session in the routes (deck slides 11 and 12)

1. `app/deps.py`: `get_db` with `with SessionLocal() as session:` and `yield session`, then `SessionDep`.
2. `app/routers/rooms.py`: replace each `raise NotImplementedError` with the session code. The list is ordered by id. An unknown room raises `RoomNotFound(room_id)`.

`pytest`: `9 passed, 4 failed`. The four are the user tests.

Then try it: `fastapi dev app/main.py`, open `/docs`, create a room, and watch the SQL in the console (`echo=True`).

## M3: users and the taken name (deck slide 13)

`app/routers/users.py`, the same way. `POST /users` with a name that exists must answer 409 with `"code": "user_exists"`: put `session.commit()` in a `try`, and in `except IntegrityError` call `session.rollback()` and raise `UserExists(payload.name)`.

`pytest`: `13 passed`.

## Bruno

The collection expects an empty database. Stop the server, **delete `chat.db`**, start the server, then run the collection: 10 requests, all green.

Then stop the server and start it again. `GET /rooms` still shows both rooms. Answer in `REPORT.md`.

## Troubleshooting

| You see | Cause |
|---|---|
| `OperationalError: no such table: rooms` | the table was not created: check that `models.py` defines it and `main.py` still has `create_all` |
| `InvalidRequestError: Class Room does not have a __table__ or __tablename__ specified` | `__tablename__` is missing |
| `TypeError: __init__() takes 1 positional argument but 2 were given` | `Room("general")`: write `Room(title="general")` |
| 500 and `ResponseValidationError` with `('response', 'id')`, input `None` | `session.commit()` is missing, so the room has no id |
| 500 and `IntegrityError: UNIQUE constraint failed: users.name` | `commit` is not inside `try` / `except IntegrityError` |
| `NoInspectionAvailable ... <class 'int'>` | `session.get(room_id, Room)`: the class comes first |
| Bruno request 01 answers 409 | `chat.db` still has the last run: delete it and restart the server |
| `ImportError: cannot import name 'get_db' from 'app.deps'` | `deps.py` is not done yet (M2) |
| `ImportError: cannot import name 'Base' from 'app.database'` | `database.py` is not done yet (M1) |

## Hand in

Commit after each milestone, fill in `REPORT.md`, push. The last commit before the deadline is graded.
