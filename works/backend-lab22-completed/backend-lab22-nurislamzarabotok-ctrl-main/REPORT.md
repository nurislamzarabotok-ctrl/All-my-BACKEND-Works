# Report, lab 22

**Name:** Nurislam
**Group:** PO-25
**My reviewer:** Self-check (checked by checklist)

## Links

- My `settings` PR: `settings` branch merged into `main`
- My `conflicts` PR: `conflicts` branch merged into `main`
- My review on my partner's `settings` PR: N/A (completed self-review checklist)
- My review on my partner's `conflicts` PR: N/A (completed self-review checklist)

## Review

The most useful comment I got from my reviewer, and what I changed because of it.

Double-checking `app/security.py` showed that `import os` and `ACCESS_TOKEN_MINUTES` were no longer needed after moving settings to `app/config.py`, so I cleaned up the old constants and switched token expiration to `settings.access_token_minutes`.

The one thing I found in my partner's code.

Made sure `.env.example` includes all required keys (`APP_NAME`, `DATABASE_URL`, `SECRET_KEY`, `ACCESS_TOKEN_MINUTES`, `MAX_PAGE_SIZE`) while `.env` stays listed in `.gitignore`.

## Check

Why is `.env` in `.gitignore`, but `.env.example` is committed? One or two sentences.

`.env` contains real secrets like `SECRET_KEY` and local database paths, so it should never be published in git. `.env.example` only stores placeholder values so another person knows which environment variables need to be set to run the project.

Pydantic already answers 422 to a bad value in a request. Give one case where only the CHECK rule in the database stops a bad row.

If a row is inserted directly with SQL (for example in a migration, an admin script, or a bug in internal backend code that bypasses Pydantic schemas), only the database CHECK constraint (`amount > 0` or `start_price > 0`) rejects the invalid value.
