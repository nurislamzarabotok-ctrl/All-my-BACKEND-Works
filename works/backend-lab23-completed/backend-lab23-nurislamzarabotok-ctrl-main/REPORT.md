# Report, lab 23

**Name:** Nurislam
**Group:** PO-25
**My reviewer:** Self-check (checked by checklist)

## Links

- My `alembic` PR: `alembic` branch merged into `main`
- My `display-name` PR: `display-name` branch merged into `main`
- My review on my partner's `alembic` PR: N/A (completed self-review checklist)
- My review on my partner's `display-name` PR: N/A (completed self-review checklist)

## Output

Paste what these two commands print:

```
8dd1966111c5 -> a1047bbde836 (head), add display_name
<base> -> 8dd1966111c5, create tables

a1047bbde836 (head)
```

## Check

Why did the first `alembic upgrade head` in part B fail, and what do the three steps change? Two or three sentences.

The first upgrade failed because the `users` table already had existing rows, so SQLite could not add a `NOT NULL` column `display_name` with a `NULL` default. The three steps fix this by first adding `display_name` as nullable, then running `UPDATE users SET display_name = name` to fill existing rows, and finally altering the column to `nullable=False`.

What happens to your users when you run `alembic downgrade -1` after part B?

All existing user rows stay in the `users` table; only the `display_name` column is dropped.
