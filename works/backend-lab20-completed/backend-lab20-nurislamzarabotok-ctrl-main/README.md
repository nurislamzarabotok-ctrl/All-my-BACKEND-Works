# Lab 20: Your own API

A new API from an empty folder: not a chat. Four lessons, 80 minutes each, on your own. You may copy code from your lab 19 repository.

## 1. Pick a service

| Service | `ITEMS` | `ACTIONS` | `ACTION` | `NEW_ITEM` | `CHANGE_ITEM` | `NEW_ACTION` | `BAD_ACTION` |
|---|---|---|---|---|---|---|---|
| Live auction | `"lots"` | `"bids"` | `"bid"` | `{"title": "Old bike", "start_price": 5000}` | `{"title": "Red bike"}` | `{"amount": 6000}` | `{"amount": -5}` |
| Food order tracker | `"orders"` | `"updates"` | `"update"` | `{"dish": "Plov", "address": "Turan 37"}` | `{"address": "Kabanbay 12"}` | `{"status": "cooking"}` | `{"status": ""}` |
| Clinic queue | `"queues"` | `"tickets"` | `"ticket"` | `{"doctor": "Dentist", "room": 12}` | `{"room": 14}` | `{"note": "check-up"}` | `{"note": ""}` |
| Live poll | `"polls"` | `"votes"` | `"vote"` | `{"question": "Pizza or plov?"}` | `{"question": "Plov or manti?"}` | `{"choice": "plov"}` | `{"choice": ""}` |

Copy the row into `service.py`. The tests read it.

Below, `/items` and `/actions` stand for your words: for the auction, `/lots` and `/lots/{id}/bids`.

## 2. Run it

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
fastapi dev app/main.py
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
fastapi dev app/main.py
```

Tests, in a second terminal: `pytest tests/test_1_basics.py` (then `test_2_database.py`, `test_3_users.py`, `test_4_live.py`).

## Lesson 1: plan and basics

Plan

- [ ] `service.py` filled in
- [ ] `ARCHITECTURE.md` filled in, no `TODO` left
- [ ] Diagram drawn (Miro, Excalidraw, tldraw, draw.io or any other tool), link in `ARCHITECTURE.md`
- [ ] Diagram exported as `docs/diagram.png`

Routes (data in a Python list)

- [ ] `GET /health`: 200 `{"status": "ok"}`
- [ ] `POST /items`: 201, 422
- [ ] `GET /items`: 200
- [ ] `GET /items/{id}`: 200, 404
- [ ] `PATCH /items/{id}`: 200, 404
- [ ] `DELETE /items/{id}`: 204, 404
- [ ] `pytest tests/test_1_basics.py`: 12 passed

## Lesson 2: database

- [ ] `app/database.py`: `engine`, `SessionLocal`, `Base`
- [ ] `app/models.py`: a table for items, a table for actions
- [ ] Lesson 1 routes use the database, not the list
- [ ] `GET /items?limit=20&offset=0`
- [ ] `POST /items/{id}/actions`: 201, 404, 422
- [ ] `GET /items/{id}/actions`: 200 oldest first, 404
- [ ] `pytest tests/test_2_database.py`: 9 passed

## Lesson 3: users

- [ ] `POST /users` with `{"name": "...", "password": "..."}`: 201, 409, 422 (password under 8 characters)
- [ ] `POST /auth/token` (form: `username`, `password`): 200 with `access_token`, 401
- [ ] `GET /users/me`: 200, 401
- [ ] `POST /items`, `PATCH /items/{id}`, `DELETE /items/{id}`, `POST /items/{id}/actions`: 401 without a token
- [ ] An item has `owner`: the name from the token
- [ ] An action has `author`: the name from the token
- [ ] `PATCH` or `DELETE` someone else's item: 403
- [ ] `pytest tests/test_3_users.py`: 13 passed

## Lesson 4: real time

- [ ] `WS /ws/items/{id}?token=...`: close with 1008 before `accept` if the token is bad or the item does not exist
- [ ] `app/realtime.py`: `ConnectionManager`, one room for each item
- [ ] To the newcomer: `{"type": "history", "bids": [...]}`, the last 20, oldest first
- [ ] To everyone: `{"type": "join", "user": "Aida", "online": 2}`
- [ ] To everyone: `{"type": "leave", "user": "Aida", "online": 1}`
- [ ] The client sends a `NEW_ACTION` body. Save it, then to everyone: `{"type": "bid", "id": 7, "author": "Aida", "amount": 6000}`
- [ ] A `BAD_ACTION` body: `{"type": "error", "detail": "..."}` to the sender only, nothing saved
- [ ] `pytest tests/test_4_live.py`: 11 passed

`"bids"` and `"bid"` are the auction's words: use your `ACTIONS` and `ACTION`.

## If a test fails

| You see | Cause |
|---|---|
| `Fill in service.py first` | `service.py` still has `TODO` or `{}` |
| `app/main.py does not start` | the error after it names the file and the line |
| `Timeout (>10.0s)` | the test waits for a WebSocket event that is never sent |
| 401 in lesson 1 or 2 tests after lesson 3 | the tests log in for you: check `POST /users` and `POST /auth/token` |

## Hand in

Commit after each lesson. Fill in `REPORT.md`. Push.
