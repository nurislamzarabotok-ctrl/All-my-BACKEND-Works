# Report, lab 18

Fill this in as you go. Write in your own words.

**Name:** Nurislam
**Group:** PO-25
**Date:** 2026-04-22

## What works

Tick only what works. "Almost works" is not ticked.

- [x] M1: five clients on `/slow/async` all answered after about 1 second
- [x] M2: `web/echo.html` gets `welcome` and the echo of every text
- [x] M3: `bye` closes with code 1000; spaces get `empty message`
- [x] `pytest`: 104 passed, 0 failed

## Three routes, five clients

Paste the last line of `tools/two_clients.py` for each case:

| Route | Before M1 | After M1 |
|---|---|---|
| `/slow/sync` | `5 clients, each route sleeps 1 s: all done in 1.1 s` | `5 clients, each route sleeps 1 s: all done in 1.1 s` |
| `/slow/async` | `5 clients, each route sleeps 1 s: all done in 5.1 s` | `5 clients, each route sleeps 1 s: all done in 1.0 s` |

Why does `/slow/sync` serve five clients together even though it calls `time.sleep`?

Because `slow_sync` is defined with a normal `def` (not `async def`), FastAPI runs each request in a separate worker thread from a thread pool. Calling `time.sleep(1)` blocks only that one worker thread while the other four threads sleep in parallel. In contrast, `async def` runs directly on the single main event loop thread, so `time.sleep` froze the entire loop until we replaced it with `await asyncio.sleep(seconds)`.

## HTTP and a WebSocket

Name one thing a WebSocket can do that a normal HTTP route cannot. What did the echo server of lab 01 have in common with `/ws/echo`?

With a WebSocket, the server can push messages to the client at any moment over a persistent two-way connection without waiting for the client to send a new request first (whereas HTTP follows a one-request, one-response cycle and closes). Like the TCP socket echo server from lab 01, `/ws/echo` accepts a connection once and stays inside a `while True` loop reading messages from the socket and sending answers back until one side closes the connection.

## Where I got stuck

The one error that took the longest. What the console or pytest said, and what the cause turned out to be. If you did not finish, write where you stopped.

In M2, my first run of `pytest` failed with an unhandled `WebSocketDisconnect` exception when the test client closed the connection. Wrapping the `while True` loop in `try ... except WebSocketDisconnect:` caught the disconnect cleanly when a client leaves.

## Sources

Course slides `backend-40-async-websocket` and FastAPI WebSockets documentation.
