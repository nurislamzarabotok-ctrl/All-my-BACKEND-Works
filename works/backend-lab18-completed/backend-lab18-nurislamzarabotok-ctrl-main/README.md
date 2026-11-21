# Lab 18: async and a first WebSocket

Lab 17 closed three holes in the chat. This repository starts from the lab 17 solution and adds two things:

1. `app/routers/slow.py`: two routes that wait one second. One of them blocks the whole server.
2. `app/routers/ws.py`: a WebSocket at `/ws/echo`. Today it refuses every connection; you make it answer.

The deck is `backend-40-async-websocket` (PDF in the group chat).

If you are stuck for more than five minutes:

1. Read [Troubleshooting](#troubleshooting).
2. Open the deck slide that the TODO names.
3. Ask your neighbour.
4. Write down where you stopped in `REPORT.md`, and go on.

**In class: M1 in 7 minutes, M2 in 15, M3 in 10.** Commit after each milestone.

## Run it

macOS / Linux:

```bash
git clone https://github.com/kilc-po25/backend-lab18-YOUR-USERNAME.git
cd backend-lab18-YOUR-USERNAME
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
fastapi dev app/main.py
```

Windows PowerShell:

```powershell
git clone https://github.com/kilc-po25/backend-lab18-YOUR-USERNAME.git
cd backend-lab18-YOUR-USERNAME
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
fastapi dev app/main.py
```

No new packages: `fastapi[standard]` already has what a WebSocket needs.

`pytest` at the start: `8 failed, 96 passed`.

| File | Its job | Milestone |
|---|---|---|
| `app/routers/slow.py` | `slow_async`: wait without blocking | M1 |
| `app/routers/ws.py` | `echo`: accept, welcome, the loop, a client that leaves | M2 |
| `app/routers/ws.py` | `echo`: `bye` and an empty text | M3 |
| `tools/two_clients.py` | sends several requests at the same moment and prints the times: ready | do not change |
| `web/echo.html` | a page that talks to `/ws/echo`: ready | do not change |

## M1: one loop, many waits (deck slides 5 and 6)

Start the server. In a second terminal, with the venv on:

```bash
python tools/two_clients.py /slow/sync 5
python tools/two_clients.py /slow/async 5
```

The sync route answers all five clients after about 1 second. The async one answers them after 1, 2, 3, 4 and 5 seconds: `time.sleep` inside an `async def` stops the event loop, and nobody else is served while it sleeps.

Replace `time.sleep(seconds)` with `await asyncio.sleep(seconds)`. Run the script again: all five after about 1 second.

`pytest`: `7 failed, 97 passed`.

## M2: an echo that stays open (deck slides 8 and 9)

In `echo`:

1. `await websocket.accept()`, then `await websocket.send_text("welcome")`.
2. In a `while True` loop: `text = await websocket.receive_text()`, then send back `"echo: " + text`.
3. Put the loop inside `try`, and catch `WebSocketDisconnect`: that is how the server learns that the client has gone.

Remove the line `await websocket.close(code=1011)`.

Open `web/echo.html` in the browser (double click is fine: a WebSocket is not checked by CORS). Type, press Enter.

`pytest`: `2 failed, 102 passed`.

## M3: two rules (deck slide 10)

- `bye`: close the connection with `await websocket.close(code=1000)` and leave the function.
- a text of only spaces: answer `empty message` and wait for the next one.

`pytest`: `104 passed`. The Bruno collection has not changed: 59 of 59. Bruno does not test WebSockets here; the tests do.

## Troubleshooting

| You see | Cause |
|---|---|
| all five clients still 1, 2, 3, 4, 5 seconds | the server did not reload, or `time.sleep` is still there |
| `RuntimeWarning: coroutine 'sleep' was never awaited` and no waiting at all | `asyncio.sleep(seconds)` without `await` |
| `NameError: asyncio` | `import asyncio` at the top of `slow.py` |
| the page says `closed, code 1006` at once | the server refused the connection: no `accept()`, or the `close(code=1011)` line is still there |
| the page shows `echo: <coroutine object ...>` again and again | `websocket.receive_text()` without `await` |
| pytest fails with `WebSocketDisconnect` in every echo test | the loop is not inside `try ... except WebSocketDisconnect` |
| pytest stops and waits forever | the server waits for a text while the test waits for `welcome`: send `welcome` right after `accept()`. Ctrl+C stops pytest |

## Hand in

Commit after each milestone, fill in `REPORT.md`, push. The last commit before the deadline is graded.
