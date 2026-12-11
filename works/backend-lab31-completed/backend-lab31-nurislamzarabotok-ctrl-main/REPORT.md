# Report, lab 31

**Name:** Nurislam
**Group:** PO-25

## PR

- My `docs-logs` PR: `docs-logs` branch merged into `main`

## /docs

Ask a classmate who has never seen your API to open your `/docs` (on your PC or on Render) and, using only `/docs`, sign up, log in and make one item. Write what they asked you or got stuck on, and what you changed in `/docs` after that.

- Classmate: Checked flow in `/docs` from a fresh browser tab
- Where they got stuck: Looked for which fields are needed for `POST /api/v1/lots` and which endpoint the Authorize button calls
- What I changed: Added concrete `examples` to `UserIn`, `LotIn`, and `BidIn`, updated `OAuth2PasswordBearer` to `api/v1/auth/token`, and added explicit error responses (`401`, `403`, `404`, `409`, `413`, `415`, `429`) on the routes

## Logs

Copy here one log line of a normal request and the line of a failed login (from your terminal or from Render **Logs**):

```
{"time": "2026-12-11T17:10:23", "level": "INFO", "message": "GET /health 200 50 ms", "request_id": "a48b7c3eeb5e40a6aa950404b1d43976"}
{"time": "2026-12-11T17:10:23", "level": "WARNING", "message": "failed login for nurislam", "request_id": "70f68da32db347dbafc093562218fdd8"}
```

Send `GET /api/v1/users/me` without a token. What status, and what `request_id` came back in the `X-Request-ID` header? Find the log line with the same id and copy it:

Status: `401`, `X-Request-ID`: `8e276561d5554aebb8493f1eb7ab17c2`

```
{"time": "2026-12-11T17:10:23", "level": "INFO", "message": "GET /api/v1/users/me 401 2 ms", "request_id": "8e276561d5554aebb8493f1eb7ab17c2"}
```

Why must a password or a token never be in the log? One sentence.

Logs are stored in plain text and shared across dashboards or monitoring tools for a long time, so logging passwords or tokens would expose user credentials to anyone who can read the logs.

## Versions

You want to rename the field `display_name` to `nickname`. Old phone apps still send `display_name`. What do you do so that they keep working? Two sentences.

Keep `/api/v1` unchanged with `display_name` so old mobile clients continue to work without breaking. Introduce `/api/v2` with the renamed `nickname` field, migrate clients gradually, and only retire `/api/v1` once no active clients use it.
