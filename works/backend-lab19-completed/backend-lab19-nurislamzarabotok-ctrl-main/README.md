# Lab 19: Rooms in real time

Lab 18 opened a WebSocket that answers only the person who sent the text. A chat needs more: everyone in a room hears every message, the message is in `chat.db` before anyone sees it, and a newcomer gets the last messages. This repository starts from the lab 18 solution.

The deck is `backend-41-rooms-realtime` (PDF in the group chat).

If you are stuck for more than five minutes:

1. Read [Troubleshooting](#troubleshooting).
2. Open the deck slide that the TODO names.
3. Ask your neighbour.
4. Write down where you stopped in `REPORT.md`, and go on.

**In class: M1 in 13 minutes, M2 in 12, M3 in 8.** Commit after each milestone.

## Run it

macOS / Linux:

```bash
git clone https://github.com/kilc-po25/backend-lab19-YOUR-USERNAME.git
cd backend-lab19-YOUR-USERNAME
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
fastapi dev app/main.py
```

Windows PowerShell:

```powershell
git clone https://github.com/kilc-po25/backend-lab19-YOUR-USERNAME.git
cd backend-lab19-YOUR-USERNAME
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
fastapi dev app/main.py
```

No new packages.

`pytest` at the start: `14 failed, 106 passed`.

| File | Its job | Milestone |
|---|---|---|
| `app/realtime.py` | `ConnectionManager`: `connect`, `disconnect`, `broadcast` | M1 |
| `app/routers/ws.py` | `room_chat`, inside the loop: check, save, send to the room | M2 |
| `app/routers/ws.py` | `room_chat`: the history for a newcomer | M3 |
| `app/routers/ws.py` | `user_from_token`, `message_event`, the 1008 check, join and leave: ready | do not change |
| `web/chat.html` | a page that logs in and joins a room: ready | do not change |

## The events

Every event is JSON with a `type`:

| `type` | Sent to | Fields |
|---|---|---|
| `history` | the newcomer only | `room_id`, `messages`: a list of `message` events |
| `join`, `leave` | everyone in the room | `room_id`, `user`, `online` |
| `message` | everyone in the room | `room_id`, `id`, `author`, `text` |
| `error` | the sender only | `detail` |

The client sends `{"text": "..."}`. The address is `/ws/rooms/{room_id}?token=...`: a browser cannot put an `Authorization` header on a WebSocket, so the token travels in the query string. No token, a bad token or an unknown room: the server closes with code 1008 before `accept`.

## M1: who is in which room (deck slides 4 and 5)

`self.rooms` is a dict: room id to a `set` of connections.

- `connect`: `await websocket.accept()`, then add the connection to the set of its room (`setdefault` makes the set the first time).
- `disconnect`: remove it with `discard`; if the set is empty, remove the room from the dict.
- `broadcast`: `await websocket.send_json(event)` for every connection of the room. Loop over `list(...)` of the set: a copy.

`pytest`: `6 failed, 114 passed`.

## M2: save, then send (deck slides 7 and 8)

Inside the loop, after `receive_json`:

1. `payload = MessageIn.model_validate(data)`. On `ValidationError` send `{"type": "error", "detail": "text must be 1 to 500 characters"}` to this client and `continue`.
2. `Message(room_id=room_id, author=user, text=payload.text)`: add, commit, refresh. The author is the token's user, as in lab 16.
3. `await manager.broadcast(room_id, message_event(message))`.

Remove the line that sends `M2 is not done yet`.

`pytest`: `2 failed, 118 passed`.

## M3: history (deck slide 9)

Replace `last = []` with the last `HISTORY` messages of the room, oldest first. Hint: order by `id` descending, `limit`, then reverse the list.

`pytest`: `120 passed`.

## Try it in two tabs

1. Start the server. Create two users and a room in `/docs` (or run the Bruno collection, 59 of 59).
2. Second terminal, in `web/`: `python -m http.server 5500`.
3. Open `http://127.0.0.1:5500/chat.html` in two tabs. Log in as Aida in one and Timur in the other, same room.
4. Write in one tab and watch the other. Close one tab: the other sees `left`.
5. Stop the server, start it again, join again: the history is still there.

## Troubleshooting

| You see | Cause |
|---|---|
| `NotImplementedError` in every room test | M1 is not finished |
| the page says `closed, code 1008` | no token, an expired token, or the room does not exist. Log in again; check the room number |
| only the sender sees the message | `websocket.send_json(...)` instead of `manager.broadcast(...)` |
| `RuntimeError: Set changed size during iteration` | `broadcast` loops over the set itself, not over `list(...)` |
| the message has no `id` in the event | `session.refresh(message)` is missing, or broadcast runs before commit |
| `KeyError` in `disconnect` | `remove` or `del` on something that is not there: use `discard` and `pop(room_id, None)` |
| history is newest first | reverse the list after the query |
| pytest stops and waits forever | an event the test waits for is never sent. Ctrl+C, then check that `history` and `join` are sent right after `connect` |

## Hand in

Commit after each milestone, fill in `REPORT.md`, push. The last commit before the deadline is graded.
