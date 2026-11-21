# Report, lab 17

Fill this in as you go. Write in your own words.

**Name:** Nurislam
**Group:** PO-25
**Date:** 2026-04-20

## What works

Tick only what works. "Almost works" is not ticked.

- [x] M1: the search uses parameters; the attacks find nothing
- [x] M2: changing someone else's password answers 403
- [x] M3: `web/index.html` shows the rooms
- [x] Bruno: 59 of 59 green
- [x] `pytest`: 91 passed, 0 failed

## The attack, before M1

Paste what the UNION search returned (the first hash is enough):

```json
[
  {
    "id": 1,
    "text": "$argon2id$v=19$m=65536,t=3,p=4$7cHT2rqRbvpJjPbghb+ArQ$ypwHVxnuZzeCq/OCa1e1QUvB0NeZ2JuPk3oQANL2skk"
  }
]
```

Write the full SQL text that the f-string built for `q = ' OR 1=1 --` in room 1. Which part of it is a comment?

```sql
SELECT id, text FROM messages WHERE room_id = 1 AND text LIKE '%' OR 1=1 --%' ORDER BY id
```

Everything from `--` to the end of the query (`--%' ORDER BY id`) becomes an SQL comment and is ignored by SQLite, while `OR 1=1` makes the `WHERE` condition true for every row in `messages` across all rooms.

## Why parameters help

After M1 the same `q` finds nothing. Where does the text `' OR 1=1 --` end up now?

With `:pattern` and `{"room_id": room_id, "pattern": f"%{q}%"}`, the string `%' OR 1=1 --%` is sent to SQLite as a bound data value, separate from the compiled SQL command. SQLite never parses it as SQL syntax (`OR` or `--`); it simply looks for a message whose literal text contains the characters `' OR 1=1 --`.

## IDOR

Before M2, what did Timur need to know to change Aida's password? Why does the check use the token and not the id in the URL?

Before M2, Timur only needed his own valid token and Aida's numeric `user_id` (`1`), which is easy to guess or read from `GET /users`. The check must compare `user_id` from the URL against `user.id` from the signed token (`if user_id != user.id: raise NotYourAccount(user_id)`), because anyone can type any number into the URL path, whereas the token proves who actually sent the request.

## CORS

Before M3, did the server answer the page's request? What did the browser do with the answer? Why does CORS not stop Bruno or curl?

Yes, the FastAPI server received `GET /rooms` and answered `200 OK` with the JSON list. However, because the page ran on `http://127.0.0.1:5500` and the response from `http://127.0.0.1:8000` had no `Access-Control-Allow-Origin` header, the browser blocked JavaScript on the page from reading the response. CORS is a browser security policy enforced only by web browsers to protect users across origins; tools like Bruno and `curl` are not browsers and do not enforce the Same-Origin Policy.

## Where I got stuck

The one error that took the longest. What the console or pytest said, and what the cause turned out to be. If you did not finish, write where you stopped.

In M1, I initially wrote `LIKE '%:pattern%'` inside single quotes in the SQL text, which gave `Incorrect number of bindings supplied` because SQLAlchemy treats `:pattern` inside quotes as a literal string rather than a parameter. Writing `LIKE :pattern` in the SQL and putting the `%` wildcards in the dictionary value `f"%{q}%"` fixed it.

## Sources

Course slides `backend-39-api-security`, FastAPI CORS tutorial, and SQLAlchemy `text()` bind parameters documentation.
