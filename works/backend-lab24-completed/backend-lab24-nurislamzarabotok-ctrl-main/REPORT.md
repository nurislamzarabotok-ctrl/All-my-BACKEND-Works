# Report, lab 24

**Name:** Nurislam
**Group:** PO-25

## PR

- My `speed` PR: `speed` branch merged into `main`

## Numbers from `python bench.py`

| Request | Before: queries | Before: ms | After selectinload: queries | After selectinload: ms | After index: ms |
|---|---|---|---|---|---|
| `GET /lots?limit=50` | 49 | 82.7 | 2 | 6.8 | 11.2 |
| `GET /lots/1/bids?limit=1000` | 431 | 592.1 | 3 | 53.9 | 43.1 |
| `GET /lots/2/bids` | 96 | 81.3 | 3 | 26.2 | 11.8 |

SQLite plan before the index: `SCAN bids`

SQLite plan after the index: `SEARCH bids USING INDEX ix_bids_lot_id (lot_id=?)`

## Check

Your item list showed 50 items but made fewer than 51 queries even before the fix. Why? (Hint: step 4 of `n-plus-1.html`.)

Some of the 50 lots belong to the same owner, and SQLAlchemy keeps already loaded `User` objects in the session identity map, so it reuses them instead of running another query for the same user id.

Why not put `index=True` on every column? One sentence.

Every index takes extra disk space and has to be updated on every `INSERT`, `UPDATE`, or `DELETE`, which slows down writes.
