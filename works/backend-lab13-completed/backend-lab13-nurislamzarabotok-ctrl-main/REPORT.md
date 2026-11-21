# Report, lab 13

Fill this in as you go. Write in your own words.

**Name:** Nurislam
**Group:** PO-25
**Date:** 2026-04-06

## What works

Tick only what works. "Almost works" is not ticked.

- [x] M1: `GET /users/{user_id}/messages`
- [x] M2: `DELETE /rooms/{room_id}` deletes the room and its messages
- [x] M3: `GET /rooms/{room_id}/stats`
- [x] M4: `/stats` with `func.count`
- [x] Bruno: 35 of 35 green
- [x] `pytest`: 42 passed, 0 failed

## Without cascade

Before you added `cascade`, deleting a room with messages failed. Copy the `[SQL: ...]` line from the error:

```
[SQL: UPDATE messages SET room_id=? WHERE messages.id = ?]
[parameters: [(None, 1), (None, 2), (None, 4)]]
```

In one or two sentences: what was SQLAlchemy trying to do, and why did the database refuse?

Without `cascade="all, delete-orphan"`, SQLAlchemy tries to keep the room's messages in the table and unlink them from the deleted room by setting their `room_id` to `NULL`. SQLite refused because `messages.room_id` has a `NOT NULL` constraint.

## With cascade

Run `DELETE /rooms/1` in `/docs` after the Bruno run up to request 30. Copy the two `DELETE FROM` statements from the console:

```
DELETE FROM messages WHERE messages.id = ?
DELETE FROM rooms WHERE rooms.id = ?
```

## Counting

Copy the `SELECT` that `by_author` sends to the database:

```
SELECT users.name, count(messages.id) AS count_1
FROM messages JOIN users ON users.id = messages.user_id
WHERE messages.room_id = ? GROUP BY users.name ORDER BY users.name
```

Why is `func.count` better than `len(session.scalars(select(Message)).all())` when a room has 100,000 messages?

`func.count` lets SQLite count the rows inside the database engine and send back a single integer. Loading 100,000 rows into Python with `.all()` would read all message texts from disk, build 100,000 `Message` objects in memory, and immediately throw them away just to get `len()`.

## Where I got stuck

The one error that took the longest. What the console or pytest said, and what the cause turned out to be. If you did not finish, write where you stopped.

In M3 `room_stats`, at first I tried `session.scalars(by_author)` instead of `session.execute(by_author)`, which only returned the author names without the message counts. Switching to `session.execute(by_author)` and unpacking `name, n` into a dictionary comprehension `{name: n for name, n in session.execute(by_author)}` fixed the test.

## Sources

Course slides `backend-34-chat-sqlite-practicum` and SQLAlchemy 2.0 documentation on `relationship` cascade options and `func.count`.
