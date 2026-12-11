# Report, lab 29

**Name:** Nurislam
**Group:** PO-25

## PR

- My `background` PR: `background` branch merged into `main`

## Requests in /docs

| # | Request | Status |
|---|---|---|
| 1 | `POST /auth/token` with a wrong password, 5 times. The 5th answer | 401 |
| 2 | The same once more. The 6th answer | 429 |
| 3 | Right away, the right password | 429 |
| 4 | The other user makes an action on your item. `GET /users/me/notifications` as you | 200 |
| 5 | `GET` your `avatar_url` with `?size=small` | 200 |
| 6 | `GET` your `avatar_url` with `?size=huge` | 422 |

What was in the `retry-after` header on line 2? What does the number mean?

`60` (or the remaining seconds up to 60); it tells the client how many seconds to wait before the oldest failed attempt leaves the 60-second window and a new login try is allowed.

## Background tasks

Why does `notify` open its own session instead of using the route's `session`? One sentence.

The route's `SessionDep` is closed right after the HTTP response is returned, before the background task runs, so `notify` must open a fresh `SessionLocal()` of its own.

Name one more slow job in your service that could run in the background. One sentence.

Sending an email or push notification when a user is outbid on an auction lot, or generating resized preview images for uploaded lot photos.

## Limits

A bot tries 1000 passwords for the user `aida`. With your code, how many tries can it make in one hour? Show the sum.

5 failed attempts per minute * 60 minutes = 300 tries in one hour (from one IP address).

Why is the login key the address and the name together, not only one of them? One sentence.

Keying only by username lets anyone lock out another user's account, while keying only by IP address would lock out everyone sharing the same Wi-Fi/NAT network.
