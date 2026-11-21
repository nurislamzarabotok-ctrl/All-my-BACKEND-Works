# Report

Fill this in before you hand the work in. Use your own words.

**Name:** Danil
**Group:** PO-25
**Date:** 21.11.2026

## What is done

Tick what works. Do not tick what "almost works".

- [x] M0: venv created, dependencies installed, `fastapi dev main.py` starts
- [x] M1: `http://localhost:8000/messages` returns `[]`
- [x] M2: `chat-api/` collection created inside the repository, first request saved as a file
- [x] M3: seven requests saved, codes match the table
- [x] M4: `local` environment, `{{baseUrl}}`, and `{{messageId}}` from the post-response script
- [x] M5: PATCH written
- [x] M6: all four PATCH checks pass

## What is in the collection

One row per saved request.

| Request file | Method and path | Status code |
|---|---|---|
| `list-messages.yml` | `GET {{baseUrl}}/messages` | `200` |
| `create-message.yml` | `POST {{baseUrl}}/messages` | `201` |
| `get-message.yml` | `GET {{baseUrl}}/messages/{{messageId}}` | `200` |
| `put-message.yml` | `PUT {{baseUrl}}/messages/{{messageId}}` | `200` |
| `patch-message.yml` | `PATCH {{baseUrl}}/messages/{{messageId}}` | `200` |
| `delete-message.yml` | `DELETE {{baseUrl}}/messages/{{messageId}}` | `204` |
| `get-missing.yml` | `GET {{baseUrl}}/messages/999999` | `404` |
| `create-invalid.yml` | `POST {{baseUrl}}/messages` | `422` |

## PATCH in your own words

What makes your PATCH different from your PUT. Not the theory, the actual lines that do it:

In `put_message`, the handler accepts `MessageIn` (both fields required) and overwrites `message.author` and `message.text` unconditionally. In `patch_message`, the handler accepts `MessagePatch`, calls `payload.model_dump(exclude_unset=True)` to get only the keys actually present in the JSON body, checks that none of them were explicitly set to `None`, and updates only those attributes with `setattr(message, field, value)`.

What happens on a PATCH with an empty body, `{}`, and why that is the correct behaviour:

`payload.model_dump(exclude_unset=True)` returns an empty dict `{}`, so the loop does not run, nothing on the message is modified, and the server returns `200 OK` with the unchanged message. That is correct because PATCH applies a partial set of changes, and applying zero changes to an existing resource is a valid no-op.

## What is unfinished



## Where you got stuck, and how you got out

At first, running the Bruno collection a second time returned `404` on `get-message`, `put-message`, and `delete-message` because message `1` had already been deleted and `create-message` created `id: 2`. I fixed it by adding the `local` environment and saving `res.body.id` into `messageId` in the post-response script of `create-message`, then replacing `/1` with `/{{messageId}}`.

---

# Homework

The `github-api/` collection, in this same repository.

## Requests

One row per request.

| Address | Method | Required parameters | Status code |
|---|---|---|---|
| `{{baseUrl}}/users/octocat` | `GET` | none | `200` |
| `{{baseUrl}}/users/octocat` | `GET` | header `If-None-Match` with ETag | `304` |
| `{{baseUrl}}/users/octocat/repos?per_page=2` | `GET` | query `per_page=2` | `200` |
| `{{baseUrl}}/users/definitely-not-real-xyz` | `GET` | none | `404` |
| `{{baseUrl}}/users/octocat` | `DELETE` | none | `404` |
| `{{baseUrl}}/users/octocat` | `POST` | none | `404` |
| `{{baseUrl}}/users/octocat` | `GET` | header `Accept: application/xml` | `415` |
| `https://httpbin.org/headers` | `GET` | none | `200` |
| `https://httpbin.org/post` | `POST` | JSON body | `200` |
| `https://httpbin.org/status/418` | `GET` | none | `418` |

## Three ways their API differs from mine

Differences in decisions, not in size. For each one: what they did, what you did, and why.

1. **Error responses:** GitHub returns a structured JSON object with `message`, `documentation_url`, and `status` so clients and developers immediately know what failed and where to read the docs. My API returns FastAPI's default `{"detail": "Message not found"}` because it is a small local service without public documentation or external consumers.

2. **Rate limiting and caching:** GitHub sends `X-RateLimit-*` headers, `Cache-Control`, and `ETag` (supporting `304 Not Modified`) to protect its servers from overload and save bandwidth across millions of clients. My API has neither rate limits nor caching because it runs locally in memory for a single user during development.

3. **Versioning and security headers:** GitHub pins API versions with `X-GitHub-Api-Version-Selected` and sends browser security and CORS headers (`Strict-Transport-Security`, `Content-Security-Policy`, `Access-Control-Allow-Origin`, `Access-Control-Expose-Headers`) so web clients can safely call it without breaking on future changes. My API has no versioning or security headers because it is not exposed to public browsers or long-term external integrations.

## Questions from HOMEWORK.md

What `ETag` saves the client from doing, and what it saves the server:

It saves the client from downloading and re-parsing the same JSON payload again (and on GitHub it does not consume the rate-limit quota). It saves the server from serializing and transmitting the full response body over the network when nothing has changed.

Why pagination is in a header rather than the body, and what breaks if a client ignores it:

Putting pagination URLs in the `Link` header keeps the response body as a pure JSON array of items instead of wrapping it in a metadata object. If a client ignores the `Link` header, it only ever sees the first page of results and silently misses the rest of the collection.

Which headers Bruno added that you never wrote, and which ones `curl` added:

Bruno automatically added `User-Agent`, `Accept`, `Accept-Encoding`, `Host`, and `Connection` (plus `Content-Type` / `Content-Length` on requests with a body). `curl` added `Host`, `User-Agent: curl/...`, and `Accept: */*`.

`404` or `405` on `DELETE /users/octocat`, and your argument for it:

`405 Method Not Allowed` is more accurate according to the HTTP specification because the resource `/users/octocat` exists (a `GET` to it returns `200`), and only the `DELETE` method is not supported on it. Returning `404` makes it look like the user does not exist, although some public APIs intentionally return `404` to hide unsupported or privileged routes.

---

## Sources

FastAPI documentation (Pydantic `model_dump(exclude_unset=True)`), Bruno documentation, GitHub REST API documentation.
