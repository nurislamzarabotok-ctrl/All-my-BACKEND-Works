# Report, lab 25

**Name:** Nurislam
**Group:** PO-25

## PR

- My `search` PR: `search` branch merged into `main`

## Numbers from `python bench.py`

| Request | Before: first id | After: rows | After: first id | After: ms |
|---|---|---|---|---|
| `?limit=20&offset=99000` | 99001 | 20 | 99001 | 28.7 |
| `?limit=20&after=99000` | 1 | 20 | 99001 | 12.1 |
| `?q=green&limit=20` | 1 | 20 | 11 | 17.6 |
| `?q=nothing&limit=20` | 1 | 0 | - | 110.0 |

`SQL only` lines after your changes:

| SQL only | ms | SQLite plan |
|---|---|---|
| `offset=99000` | 15.97 | `SCAN lots` |
| `after=99000` | 0.24 | `SEARCH lots USING INTEGER PRIMARY KEY (rowid>?)` |
| `q=nothing` | 90.05 | `SCAN lots` |

## Check

I searched for a Russian word in small letters. What I typed, what was in the item, and what I got:

The lot had `Велосипед` in `title`, I searched with `?q=велосипед`, and got an empty list `[]`.

Why? One sentence.

SQLite's built-in `lower()` only converts ASCII Latin characters, so Cyrillic uppercase `В` and lowercase `в` do not match in SQLite `LIKE`.

Page 1 was `?limit=3`. Then someone deleted one of those 3 items. Which item does `?limit=3&offset=3` never show? (Hint: `pages.html`.)

The 4th item (the first item that should have appeared on page 2) shifts up into position 3, so `offset=3` skips over it and never shows it.

`q=green` and `q=nothing` both have the plan `SCAN`, but `q=nothing` is much slower. Why? One sentence.

`q=green` stops scanning as soon as it finds 20 matching rows (`LIMIT 20`), while `q=nothing` finds no matches and has to scan all 100 000 rows in the table.
