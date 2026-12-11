# Report, lab 32

**Name:** Nurislam
**Group:** PO-25

## PR

- My `load` PR: `load` branch merged into `main`

## My computer

Processor and number of cores (Windows: Task Manager, Performance; macOS: About This Mac):

11th Gen Intel(R) Core(TM) i5-1135G7 @ 2.40GHz, 4 physical cores (8 logical processors).

## The four runs

From the **Aggregated** row of each run:

| Run | Users | Requests/s | 50 % (ms) | 95 % (ms) | Failures |
|---|---|---|---|---|---|
| A | Visitor, 50 | 11.1 | 2600 | 9700 | 0 |
| B | Forgetful, 50 | 6.0 | 5600 | 9600 | 0 |
| C | Forgetful, 200 | 1.4 | 66000 | 96000 | 105 |
| D | Forgetful, 200, 4 processes | 6.3 | 9400 | 28000 | 8 |

## What broke

In run C, at how many users did errors start?

Around 200 users (shortly after ramping to 200 concurrent users and hitting the 30-second connection pool wait timeout).

The last line of one `ERROR` from the server log:

```
sqlalchemy.exc.TimeoutError: QueuePool limit of size 5 overflow 10 reached, connection timed out, timeout 30.00 (Background on this error at: https://sqlalche.me/e/21/3o7r)
```

What is the bottleneck, in your words? Two sentences.

The CPU is saturated computing Argon2 password hashes on a single Python process, so requests stay open for seconds while holding SQLAlchemy database connections. Because the default pool only allows 15 connections (5 + 10 overflow), waiting requests time out after 30 seconds and fail with 500.

## Questions

In run B, how many times slower was `POST /auth/token` than `GET /users/me` (compare 50 %)?

`POST /api/v1/auth/token` had a 50% median of 5200 ms vs 3700 ms for `GET /api/v1/users/me` (~1.4x slower under 50 concurrent users because `/auth/token` runs heavy Argon2 verification while `/users/me` only verifies a JWT signature and reads one row).

Why must a phone app keep its token instead of logging in again? One sentence.

Logging in before every request forces the server to run expensive Argon2 password verification repeatedly, wasting CPU and quickly exhausting server capacity, whereas reusing the JWT access token (and rotating via refresh tokens) is cheap.

With 4 processes, how many failed logins can a bot try in one minute, and why? One sentence.

Up to 20 failed logins per minute (4 x 5), because each worker process keeps its own separate in-memory `login_limiter` dictionary instead of sharing one counter.
