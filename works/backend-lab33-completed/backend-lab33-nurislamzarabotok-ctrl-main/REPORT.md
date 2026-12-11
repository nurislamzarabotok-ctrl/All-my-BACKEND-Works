# Report, lab 33

**Name:** Nurislam
**Group:** PO-25

## PR

- My `redis` PR: `redis` branch merged into `main`

## Cache in /docs or Bruno

| # | Request | Status | X-Cache |
|---|---|---|---|
| 1 | `GET` one item | 200 | MISS |
| 2 | The same again | 200 | HIT |
| 3 | `PATCH` that item | 200 | - |
| 4 | `GET` it again | 200 | MISS |
| 5 | After 60 s with no requests, `GET` it again | 200 | MISS |

Why is line 4 not a HIT? One sentence.

`PATCH /lots/{lot_id}` calls `forget(lot_id)` after committing, which deletes `lots:{lot_id}` from Redis so the next `GET` reads fresh data from the database instead of returning stale cache.

## On Render

- My `/health` address and its answer: `https://live-auction-nurislam.onrender.com/health` -> `{"status": "ok", "redis": "ok"}`
- `X-Cache` on the second GET of an item on Render: `HIT`

## Questions

Name one place in your code that changes an item or its actions and must call `forget`. What would users see if you forgot it there?

In `app/routers/ws.py` (`lot_live`), when a bid arrives over WebSocket and is committed to the database, it must call `forget(lot_id)`; otherwise `GET /lots/{lot_id}/bids` would keep returning the stale cached list without the new bid for up to 60 seconds.

Lab 32, run D: with 4 processes, how many failed logins per minute could a bot try before this lab, and how many now? Why? Two sentences.

Before this lab, each of the 4 uvicorn workers had its own in-memory `RateLimiter`, so a bot could attempt up to 20 failed logins per minute (5 per worker). Now all 4 processes increment and read the same Redis sorted set key (`limit:login:<ip>:<name>`), so the limit stays strictly at 5 attempts per minute total.

Free Redis on Render loses everything on a restart. Why is that fine for this lab, and what must never be stored only there? Two sentences.

It is fine for response caches and 60-second rate-limit windows because cached answers are rebuilt from the database on the next MISS and rate counters naturally expire every minute anyway. Persistent data that cannot be lost (such as users, lots, bids, or refresh tokens) must always live in Postgres, never only in Redis.
