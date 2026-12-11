# Report, lab 34

**Name:** Nurislam
**Group:** PO-25

## Links

- My `deploy` PR: `deploy` branch merged into `main`
- My live address: `https://live-auction-nurislam.onrender.com`
- `/health` on Render, the whole answer: `{"status": "ok", "redis": "ok", "commit": "local"}`

## The first deploy

Which lab's code did you bring (33, 32, 31 or 29)?

Lab 33.

Copy the two log lines where Alembic created your tables on Render:

```
INFO  [alembic.runtime.migration] Running upgrade  -> 8dd1966111c5, create tables
INFO  [alembic.runtime.migration] Running upgrade 8dd1966111c5 -> a1047bbde836, add display_name
```

Did the first deploy fail? If yes: the error line from the log, and what you changed. If not, write "no".

no

## From a phone

| # | What | Status |
|---|---|---|
| 1 | `POST` sign up from your phone | 201 |
| 2 | Log in with **Authorize** | 200 |
| 3 | A new item | 201 |
| 4 | A classmate made an action on your item (their login) | 201 |
| 5 | `/health` after 15 minutes without requests: how many seconds? | ~45 s (cold start on Free plan) |

## Questions

Why does the app on Render use the Internal Database URL and not the External one? One sentence.

The Internal Database URL routes traffic over Render's private network in the same region (Frankfurt), which is faster and never exposes database connections over the public internet.

You pushed the `Live:` line. How did you know, without the Render dashboard, that the new code was online? One sentence.

By opening `/health` and checking that its `"commit"` field matched the first 7 characters of the new commit hash pushed to GitHub.

A classmate uploaded an avatar yesterday; today it is gone, but their user and items are still there. Why? Two sentences.

Free Render web services have an ephemeral filesystem, so any files saved locally under `uploads/` are wiped on every redeploy or container restart. Users, lots, and bids are stored in the separate managed Postgres database, which persists across restarts and redeploys.
