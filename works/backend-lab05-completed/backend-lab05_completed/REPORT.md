# Report, lab 05

**Name:** Danil
**Group:** PO-25
**Date:** 21.11.2026

## What works

- [x] M1: the app answers `GET /tasks`
- [x] M2: `TaskIn`, `TaskPatch` and `Task` pass the shell checks
- [x] M3: all six routes and the 404 handler. Bruno, fastapi: 13 of 13
- [x] M4: tasks survive a restart
- [x] M5: one log line per request
- [x] Both servers: socket 13 of 13, fastapi 13 of 13

## The traceback from M3

```
  File ".../fastapi/routing.py", line 212, in run_endpoint_function
    return await run_in_threadpool(dependant.call, **values)
  File ".../main.py", line 64, in get_task          <-- my file
    return store.get(task_id)
  File ".../storage.py", line 42, in get            <-- my file
    raise TaskNotFound(task_id)
errors.TaskNotFound: Task 999 not found             <-- my file
```

## The same request, two servers

| Request | Lab 04 (socket) | Lab 05 (FastAPI) |
|---|---|---|
| `POST /tasks`, body `{"title": "x"` | `400 Bad Request`, `<h1>Bad Request</h1>` | `422 Unprocessable Content`, JSON with `type: "json_invalid"` and exact error position |
| `GET /tasks/abc` | `400 Bad Request`, `<h1>Bad Request</h1>` | `422 Unprocessable Content`, JSON with `loc: ["path", "task_id"]`, `type: "int_parsing"` |
| `PATCH /tasks/1`, body `{"done": "yes"}` | `422 Unprocessable Content`, `{"detail": "done must be true or false"}` | `200 OK`, updates `done` to `true` (Pydantic coerces `"yes"` to `True`) |

- For broken JSON (`{"title": "x"`), Lab 05's JSON body is more helpful because it pinpoints the syntax error, though `400` from Lab 04 is arguably more accurate semantically for malformed JSON.
- For `GET /tasks/abc`, Lab 05 is better because it returns structured JSON naming `["path", "task_id"]` instead of a generic HTML `400`.
- For `{"done": "yes"}`, Lab 04 is stricter and safer because `"yes"` is a string, not a JSON boolean, whereas Pydantic's default lax mode silently coerces it to `True`.

## What FastAPI did for you

| Job | Lab 04: where you wrote it | Lab 05: what does it |
|---|---|---|
| reading the body to `Content-Length` | `server.py`, `handle_client()` (`while len(body) < length`) | Uvicorn / Starlette ASGI server |
| turning the JSON text into a dict | `tasks.py`, `json.loads(body)` | FastAPI request body parser |
| `"7"` from the path becoming the number 7 | `tasks.py`, `int(task_id)` in each handler | FastAPI path parameter parsing via `task_id: int` |
| checking that `title` is there and not blank | `tasks.py`, `check_new()` / `check_patch()` | Pydantic `TaskIn` / `TaskPatch` with `Field` and `@field_validator` |
| answering 405 for `PATCH /tasks` | `router.py`, `path_exists()` + `server.py`, `handle_client()` | Starlette / FastAPI router automatically |
| turning the result into JSON bytes with a status line | `server.py`, `respond_json()` and `respond()` | FastAPI `response_model` serialization + Uvicorn |

`tasks.py` from lab 04 is 125 lines long; in lab 05, `schemas.py` (39 lines), `storage.py` (without M4/M5, ~35 lines) and `main.py` (without M5, ~45 lines) total ~119 lines while doing much stricter, self-documenting validation and generating `/docs`.

## Where I got stuck

In `TaskPatch`, putting the `not_null` validator below `not_blank` caused `PATCH {"title": null}` to crash with `AttributeError: 'NoneType' object has no attribute 'strip'`. Moving `@field_validator("title", "done")` above `not_blank` fixed it immediately.

## Sources

FastAPI documentation, Pydantic v2 documentation (`Field`, `field_validator`, `TypeAdapter`), `pydantic-settings` documentation.
