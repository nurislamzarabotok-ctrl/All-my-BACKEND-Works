# Report, lab 19

Fill this in as you go. Write in your own words.

**Name:** Nurislam
**Group:** PO-25
**Date:** 2026-04-27

## What works

Tick only what works. "Almost works" is not ticked.

- [x] M1: `ConnectionManager`
- [x] M2: a message is saved and reaches everyone in the room
- [x] M3: a newcomer gets the last 20 messages, oldest first
- [x] two tabs: Aida and Timur chat in the same room
- [x] after a server restart the history is still there
- [x] `pytest`: 120 passed, 0 failed

## Two tabs

Copy what one tab showed, from joining to the other user leaving:

```
room 1: 3 earlier messages
Aida: hello everyone
Timur: on my way
Aida: where is the meeting?
Aida joined, 1 online
Timur joined, 2 online
Aida: hey Timur, we are here
Timur: got it, joining now
Timur left, 1 online
```

## Why save first

The server commits the message and only then sends it to the room. What could go wrong if it sent first and saved after?

1. Before `session.commit()` and `session.refresh(message)`, the new `Message` object does not have its database-generated `id` yet (`message.id` would be `None`).
2. If the database commit failed (or the server crashed right after broadcasting), everyone in the room would see a message on screen that was never actually saved in `chat.db` and would disappear on refresh.

## The token in the address

The token travels as `?token=...`. Where could it end up written down that a header would not? Why do we still do it?

A query parameter in the URL is part of the request path, so `?token=...` can end up recorded in plain text in web server access logs, reverse-proxy logs, or browser history, whereas `Authorization` headers are not logged by default. We still pass it in the query string because the standard browser `new WebSocket(url)` API does not allow setting custom HTTP headers like `Authorization: Bearer ...` on the opening handshake.

## Where I got stuck

The one error that took the longest. What the console or pytest said, and what the cause turned out to be. If you did not finish, write where you stopped.

In M3, getting the last 20 messages in chronological order failed `test_history_shows_earlier_messages_oldest_first` at first because `.order_by(Message.id.desc()).limit(HISTORY)` returns the 20 newest messages in newest-first order. Reversing the query result in Python with `list(reversed(session.scalars(stmt).all()))` gave the last 20 messages oldest-first.

## Sources

Course slides `backend-41-rooms-realtime` and FastAPI WebSockets (`ConnectionManager`) documentation.
