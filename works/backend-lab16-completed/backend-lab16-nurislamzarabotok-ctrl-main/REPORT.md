# Report, lab 16

Fill this in as you go. Write in your own words.

**Name:** Nurislam
**Group:** PO-25
**Date:** 2026-04-15

## What works

Tick only what works. "Almost works" is not ticked.

- [x] M1: `get_current_user`, `GET /users/me` shows who I am
- [x] M2: the author of a new message comes from the token
- [x] M3: changing or deleting someone else's message answers 403
- [x] Bruno: 50 of 50 green
- [x] `pytest`: 75 passed, 0 failed

## 401 or 403

Fill in the status code the server answers, and say in one sentence why.

| Request | Status | Why |
|---|---|---|
| `PATCH /rooms/1/messages/1` with no `Authorization` header | 401 | `oauth2_scheme` sees no `Authorization: Bearer` header and rejects the unauthenticated request before the route runs. |
| the same with an expired token | 401 | `read_access_token` raises `jwt.ExpiredSignatureError` (a `jwt.InvalidTokenError`), which `get_current_user` turns into `InvalidToken` (401). |
| the same with Timur's token, message 1 is Aida's | 403 | Timur's token is valid (authentication succeeds), but `message.user_id != user.id` so `get_own_message` raises `NotYourMessage` (403 Forbidden). |
| `DELETE /rooms/1/messages/99` with Timur's token | 404 | `get_own_message` calls `get_message_in_room` first, which checks if message 99 exists and raises `MessageNotFound` (404) before checking ownership. |

## The body cannot choose the author

Send `{"author": "Aida", "text": "hi"}` with Timur's token. Who is the author in the answer? Why does the `author` field in the body change nothing?

The author in the answer is `Timur`. `MessageIn` no longer has an `author` field, so Pydantic ignores the extra `"author": "Aida"` key in the JSON body, and `create_message` sets `author=user` directly from `CurrentUser` (resolved from Timur's JWT token).

## Where I got stuck

The one error that took the longest. What the console or pytest said, and what the cause turned out to be. If you did not finish, write where you stopped.

In M1, I first used `session.get(User, payload["sub"])`, which caused `GET /users/me` to fail because `session.get` looks up by primary key (`id`), while `payload["sub"]` is the user's `name`. Changing it to `session.scalar(select(User).where(User.name == payload["sub"]))` fixed the lookup.

## Sources

Course slides `backend-37-protected-endpoints` and FastAPI Security (`OAuth2PasswordBearer`) documentation.
