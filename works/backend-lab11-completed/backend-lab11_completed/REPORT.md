# Report, lab 11

**Name:** Danil
**Group:** PO-25
**Date:** 21.11.2026

## What works

- [x] M1: `database.py`, `models.py`
- [x] M2: `deps.py`, `/rooms`
- [x] M3: `/users`, 409 for a taken name
- [x] Bruno: 10 of 10 green
- [x] `pytest`: 13 passed, 0 failed

## The SQL you saw

```sql
BEGIN (implicit)
INSERT INTO rooms (title) VALUES (?)
[generated in 0.00021s] ('general',)
COMMIT
```

The `?` is a parameter placeholder used by SQLAlchemy and SQLite so user input is sent separately from the SQL statement. In lesson 30 we learned that parameterized queries prevent SQL injection because the database treats bound values strictly as data, never as executable SQL.

## After a restart

In lab 08 rooms lived in an in-memory Python list, which disappeared when the process stopped. In lab 11 they are saved to the SQLite file `chat.db` on disk via `engine = create_engine("sqlite:///chat.db", echo=True)` in `app/database.py` (line 4), and persisted with `session.commit()`.

## Lab 08 and lab 11

| Job | Lab 08: where | Lab 11: what does it |
|---|---|---|
| giving the next id | `next_id` counter in Python | SQLite `INTEGER PRIMARY KEY` auto-increment via `mapped_column(primary_key=True)` |
| refusing a second user named Aida | loop checking existing names in list | `unique=True` constraint on `User.name` + catching `IntegrityError` and `session.rollback()` |
| "room 99 does not exist" | helper searching the Python list | `session.get(Room, room_id)` returning `None` -> `raise RoomNotFound(room_id)` |
| one storage for every route | shared global lists in a module | `chat.db` accessed via `SessionDep` (`Depends(get_db)`) |

## Where I got stuck

Forgot to call `session.rollback()` inside `except IntegrityError` when creating a duplicate user, which left the session in an invalid state for subsequent queries. Adding `session.rollback()` before `raise UserExists(payload.name)` fixed it.

## Sources

SQLAlchemy 2.0 documentation, FastAPI documentation.
