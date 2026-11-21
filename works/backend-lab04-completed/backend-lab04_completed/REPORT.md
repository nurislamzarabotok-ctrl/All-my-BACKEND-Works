# Report, lab 04

**Name:** Danil
**Group:** PO-25
**Date:** 21.11.2026

## What works

- [x] TODO 0: PUT, PATCH and DELETE reach the router
- [x] TODO 1: GET /tasks/{task_id}
- [x] TODO 2: DELETE /tasks/{task_id}
- [x] TODO 3: PUT /tasks/{task_id}
- [x] TODO 4: PATCH /tasks/{task_id}
- [x] TODO 5: 405 for a path that exists with another method
- [x] Bruno: 13 of 13 green

## Part 1: following one request

Where does the server learn how long the body is? (file, function)

In `server.py`, `handle_client()`: it reads the `content-length` header from the `headers` dict (`length = int(headers.get("content-length", 0))`).

What happens to a POST with broken JSON? Which line raises, which line catches, which status comes back?

`json.loads(body)` in `tasks.py` (`create_task`) raises `json.JSONDecodeError`, which is a subclass of `ValueError`. `except ValueError:` in `server.py` (`handle_client`) catches it and returns `400 Bad Request`.

Why does `create_task` return a pair and not just the task?

Because JSON routes need different HTTP status codes (`201`, `200`, `204`, `404`, `422`), whereas the old HTML handlers return a plain string and always get `200`. Returning `(status, data)` lets `handle_client` pass both to `respond_json(conn, status, data)`.

## Break it on purpose

Undoing the body-reading change in TODO 0: what happened, and why:

`09 Replace task` still worked because the request headers and short JSON body together were well under 1024 bytes, so the first `conn.recv(1024)` inside `read_request()` already brought the entire body along with the headers. It would break on a body larger than 1024 bytes or split across TCP packets.

`POST /tasks` with `{"title": "x"`: the status, and where it came from:

`400 Bad Request`. `json.loads(body)` raised `JSONDecodeError` (a `ValueError`), which was caught by `except ValueError:` in `server.py` (`handle_client`).

The short body: what you saw, and which lines did it:

After 5 seconds the server answered `HTTP/1.1 408 Request Timeout` with `<h1>Request Timeout</h1>`. The `while len(body) < length: chunk = conn.recv(...)` loop in `server.py` (`handle_client`) waited until the socket timeout (`config.TIMEOUT = 5.0`) expired, raised `TimeoutError`, and `except TimeoutError:` sent `408`.

`{"done": 1}`: what your server answered:

`422 Unprocessable Content` with `{"detail": "done must be true or false"}`. In Python `bool` is a subclass of `int`, not the other way around, so `isinstance(1, bool)` is `False` and `check_patch` rejected it.

## Where I got stuck

At first `PATCH /tasks` returned `404` right after TODO 0 because `find_route` only checked matching `(method, path)` pairs. Adding `path_exists(path)` in `router.py` and calling it in `server.py` when `route is None` separated `405` (existing path, wrong method) from `404` (unknown path).

## Sources

Python standard library documentation (`socket`, `json`, `dataclasses`).
