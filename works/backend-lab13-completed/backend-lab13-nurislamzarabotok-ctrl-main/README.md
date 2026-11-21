# Lab 13: The chat on SQLite, practicum

Lab 12 finished the chat on `chat.db`: users, rooms and messages inside rooms. This repository starts from its solution and adds four things the chat still cannot do. Everything that worked before must keep working: the 32 old tests and Bruno requests 01 to 26 stay green.

The deck is `backend-34-chat-sqlite-practicum` (PDF in the group chat).

If you are stuck for more than five minutes:

1. Read [Troubleshooting](#troubleshooting).
2. Open the deck slide that the TODO names.
3. Ask your neighbour.
4. Write down where you stopped in `REPORT.md`, and go on.

**In class: M1 and M2 in the first 25 minutes, M3 in the next 20. M4 if you have time.** Commit after each milestone.

## Run it

macOS / Linux:

```bash
git clone https://github.com/kilc-po25/backend-lab13-YOUR-USERNAME.git
cd backend-lab13-YOUR-USERNAME
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
fastapi dev app/main.py
```

Windows PowerShell:

```powershell
git clone https://github.com/kilc-po25/backend-lab13-YOUR-USERNAME.git
cd backend-lab13-YOUR-USERNAME
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
fastapi dev app/main.py
```

`pytest` uses `test.db`, emptied before every test. At the start: `10 failed, 32 passed`. The 32 are the tests of lab 12; the 10 new ones are in `tests/test_practicum.py`.

| File | Its job | Milestone |
|---|---|---|
| `app/routers/users.py` | `list_user_messages` | M1 |
| `app/models.py` | `cascade` on `Room.messages` | M2 |
| `app/routers/rooms.py` | `delete_room` | M2 |
| `app/routers/rooms.py` | `room_stats` | M3 |
| `app/routers/stats.py` | `get_stats` with `func.count` | M4 |
| everything else | as in lab 12 | do not change |

## M1: one user's messages (deck slide 4)

`GET /users/{user_id}/messages`: all messages of the user from every room, newest first. Unknown user: `UserNotFound(user_id)`. A user with no messages gets `[]`, not 404.

Nothing new here: `session.get`, `select`, `where`, `order_by` from labs 11 and 12.

`pytest`: `7 failed, 35 passed`.

## M2: delete a room with its messages (deck slides 5 and 6)

1. `delete_room`: the room or `RoomNotFound(room_id)`, then `session.delete(room)` and `commit`. Answer 204.
2. Run `pytest`. Deleting a room that has messages fails with `IntegrityError: NOT NULL constraint failed: messages.room_id`. Read the `[SQL: ...]` line: what did SQLAlchemy try to do with the messages?
3. In `app/models.py`, give `Room.messages` the argument `cascade="all, delete-orphan"`.

`pytest`: `3 failed, 39 passed`.

## M3: statistics of one room (deck slides 7 to 9)

`GET /rooms/{room_id}/stats` answers:

```json
{"room_id": 1, "title": "general", "messages": 3, "pinned": 1,
 "by_author": {"Aida": 2, "Timur": 1}}
```

Count in the database with `func.count`, not with `len()` of a list. `by_author` is one `select` with `join`, `where`, `group_by` and `order_by`. An empty room has `"by_author": {}`.

`pytest`: `42 passed`.

## M4, if you have time: `/stats` without loading rows (deck slide 10)

`get_stats` loads every message into Python to count them. Rewrite it with `func.count`. The answer must not change: the old test and Bruno requests 26 and 34 check it. In the console (`echo=True`), the old version prints `SELECT messages.id, messages.room_id, ...`, the new one `SELECT count(messages.id)`.

## Bruno

Stop the server, **delete `chat.db`**, start the server, run the collection: 35 requests, all green. Requests 01 to 26 are the lab 12 collection, unchanged.

## Troubleshooting

| You see | Cause |
|---|---|
| `IntegrityError: NOT NULL constraint failed: messages.room_id` and `UPDATE messages SET room_id=?` | `Room.messages` has no `cascade`: SQLAlchemy tries to keep the messages and empty their `room_id` |
| `GET /users/1/messages` answers `[1, 4]`, the test wants `[4, 1]` | no `order_by(Message.id.desc())` |
| `GET /users/99/messages` answers `[]` with 200 | the user is not checked before the `select` |
| `by_author` is `{"Aida": 3}` with only Aida in it, or a count of all rooms | `group_by` is missing, or the `where` on `room_id` is missing |
| `TypeError: 'Row' object ...` or `by_author` is a list | `session.execute(stmt)` gives rows `(name, count)`: build the dict, `{name: n for name, n in ...}` |
| Bruno request 01 answers 409 | `chat.db` still has the last run: delete it and restart the server |

## Hand in

Commit after each milestone, fill in `REPORT.md`, push. The last commit before the deadline is graded.
