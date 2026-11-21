# Report, lab 12

Fill this in as you go. Write in your own words.

**Name:** Nurislam
**Group:** PO-25
**Date:** 2026-04-01

## What works

Tick only what works. "Almost works" is not ticked.

- [x] M1: `Message` and the four relationships
- [x] M2: `author` in `MessageOut`, the list, a new message
- [x] M3: one message, PATCH, DELETE
- [x] Bruno: 26 of 26 green
- [x] `pytest`: 32 passed, 0 failed

## The SQL behind an attribute

With the server running, open `GET /rooms/1/messages` in `/docs` after the Bruno run. In the console, find the `SELECT` that reads from `users`. Copy it:

```sql
SELECT users.id AS users_id, users.name AS users_name
FROM users
WHERE users.id = ?
```

Which line of your code made SQLAlchemy run it? (Hint: you did not write `SELECT` anywhere.)

When FastAPI serializes the returned list of `Message` objects using `response_model=list[MessageOut]`, Pydantic reads `message.author` (for `author: UserOut` in `app/schemas.py`). Accessing the `author` relationship attribute triggers SQLAlchemy's lazy loading to query `users` by `user_id`.

## Lab 08 and lab 12

1. In lab 08, `POST /rooms/1/messages` with `{"author": "Nobody", "text": "hi"}` answered 201. What does it answer now, and which part of the database design is the reason?

Now it answers `404 Not Found` (`"code": "user_not_found"`). In `chat.db`, `messages` does not store an arbitrary author string; instead, `messages.user_id` is a foreign key (`ForeignKey("users.id")`) pointing to a real row in the `users` table, so the user must exist in `users` before writing a message.

2. In `list_messages`, the filter by author needs `join(Message.author)`. Why is `where(Message.author == author)` with a name not enough?

`Message.author` is a SQLAlchemy relationship to the `User` model (backed by `messages.user_id`), not a string column on `messages`. The user's `name` lives in the `users` table, so SQL needs a `JOIN` between `messages` and `users` to filter by `User.name == author`.

## Where I got stuck

The one error that took the longest. What the console or pytest said, and what the cause turned out to be. If you did not finish, write where you stopped.

In M1, I initially got `InvalidRequestError: Mapper 'Mapper[Message(messages)]' has no property 'author'` when running `pytest` because I added `back_populates="author"` on `User.messages` before defining `author: Mapped["User"] = relationship(back_populates="messages")` on `Message`. Defining both sides of the relationship together fixed the mapper initialization.

## Sources

Course slides `backend-33-one-to-many` and SQLAlchemy 2.0 ORM relationship documentation.
