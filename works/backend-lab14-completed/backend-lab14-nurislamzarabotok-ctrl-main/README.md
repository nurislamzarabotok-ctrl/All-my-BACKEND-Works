# Lab 14: Passwords in chat.db

Lab 13 finished the chat on `chat.db`, but a user is still only a name: anyone who knows it can write as that person. This repository starts from the lab 13 solution and gives every user a password. The server keeps an Argon2 hash of it, never the password, and never sends either back.

The deck is `backend-35-registration-hashing` (PDF in the group chat).

If you are stuck for more than five minutes:

1. Read [Troubleshooting](#troubleshooting).
2. Open the deck slide that the TODO names.
3. Ask your neighbour.
4. Write down where you stopped in `REPORT.md`, and go on.

**In class: M1 in 10 minutes, M2 in 20, M3 in 10.** Commit after each milestone.

## Run it

macOS / Linux:

```bash
git clone https://github.com/kilc-po25/backend-lab14-YOUR-USERNAME.git
cd backend-lab14-YOUR-USERNAME
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
fastapi dev app/main.py
```

Windows PowerShell:

```powershell
git clone https://github.com/kilc-po25/backend-lab14-YOUR-USERNAME.git
cd backend-lab14-YOUR-USERNAME
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
fastapi dev app/main.py
```

`requirements.txt` has a new line, `pwdlib[argon2]`: run `pip install -r requirements.txt` again even if you copied an old venv.

`pytest` at the start: `12 failed, 39 passed`. Every old test now registers users with a password, `PASSWORD` in `tests/db.py`.

| File | Its job | Milestone |
|---|---|---|
| `app/security.py` | `hash_password`, `verify_password` | M1 |
| `app/models.py` | the column `password_hash` | M2 |
| `app/schemas.py` | the field `password` in `UserIn` | M2 |
| `app/routers/users.py` | `create_user` stores the hash | M2 |
| `tests/test_register.py` | `test_same_password_gives_different_hashes` | M3 |
| everything else | as in lab 13 | do not change |

## M1: hash and verify (deck slides 5 to 7)

In `app/security.py`: `password_hash = PasswordHash.recommended()`, then `hash_password` returns `password_hash.hash(password)` and `verify_password` returns `password_hash.verify(password, hashed)`. The password comes first.

Try it in the Python console before you run the tests:

```python
>>> from app.security import hash_password, verify_password
>>> hash_password("kilc-chat-2026")
```

`pytest`: `9 failed, 42 passed`.

## M2: registration (deck slides 8 to 10)

1. `User.password_hash`: a `str` column.
2. `UserIn.password`: from 8 to 128 characters. `UserOut` does not change: no password and no hash in the answer.
3. `create_user`: `User(name=..., password_hash=hash_password(payload.password))`.

`pytest`: `1 failed, 50 passed`. The one left is yours.

## M3: your own test (deck slide 11)

Write `test_same_password_gives_different_hashes`: register Aida and Timur with the same `PASSWORD`, then assert that `stored_hash("Aida")` and `stored_hash("Timur")` are different.

`pytest`: `51 passed`.

## Bruno

Stop the server, **delete `chat.db`** (its `users` table has no `password_hash` column), start the server, run the collection: 38 requests, all green. Requests 01 to 03 now send a password; 36 to 38 are new.

Then look at what the database keeps:

```bash
sqlite3 chat.db "SELECT id, name, password_hash FROM users"
```

No `sqlite3` on Windows? Open `chat.db` in the SQLite viewer from lab 10.

## Troubleshooting

| You see | Cause |
|---|---|
| `ModuleNotFoundError: No module named 'pwdlib'` | `pip install -r requirements.txt` inside the venv |
| `OperationalError: table users has no column named password_hash` | the old `chat.db`: `create_all` does not change a table that exists. Delete it and restart |
| every new user answers 409 `user_exists` | `password_hash` is not set: NOT NULL fails, and `except IntegrityError` catches that too |
| `UnknownHashError: This hash can't be identified` | `verify(hashed, password)`: the password comes first |
| the answer has `password_hash` in it | `response_model=UserOut` is missing on the route |
| `TypeError: 'password_hash' is an invalid keyword argument for User` | the column is not in the model yet |
| Bruno request 01 answers 409 | `chat.db` still has the last run: delete it and restart the server |

## Hand in

Commit after each milestone, fill in `REPORT.md`, push. The last commit before the deadline is graded.
