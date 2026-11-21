# Report, lab 20

**Name:** Nurislam
**Group:** PO-25
**Service:** Live auction

## What works

Tick only what works.

- [x] Lesson 1: `pytest tests/test_1_basics.py`: 12 of 12
- [x] Lesson 2: `pytest tests/test_2_database.py`: 9 of 9
- [x] Lesson 3: `pytest tests/test_3_users.py`: 13 of 13
- [x] Lesson 4: `pytest tests/test_4_live.py`: 11 of 11

## What I changed from my plan

What is different from `ARCHITECTURE.md` now, and why.

In `app/models.py`, the tests expect `"owner"` on a lot and `"author"` on a bid to be the user's `name` string (e.g. `"owner": "Aida"`), while the database tables store `owner_id` and `user_id` as foreign keys to `users.id`. To keep the database normalized as planned in `ARCHITECTURE.md` while returning strings in `LotOut` and `BidOut`, I named the SQLAlchemy relationships `owner_user` and `author_user` and added `@property def owner(self) -> str` and `@property def author(self) -> str` on the `Lot` and `Bid` models.

## Where I got stuck

The one error that took the longest. What pytest or the console said, and what the cause was. If you did not finish, write where you stopped.

In Lesson 4 (`test_history_has_earlier_actions_oldest_first`), the WebSocket `history` event initially failed because in Lab 19 the field was called `"messages"`, whereas in Lab 20 for the live auction service the test checks `history["bids"]` (matching `ACTIONS = "bids"`) and expects each event's `"type"` to be `"bid"` (matching `ACTION = "bid"`). Updating `lot_live` in `app/routers/ws.py` to send `{"type": "history", "bids": [...]}` and `{"type": "bid", "id": ..., "author": ..., "amount": ...}` made all 11 live tests pass.
