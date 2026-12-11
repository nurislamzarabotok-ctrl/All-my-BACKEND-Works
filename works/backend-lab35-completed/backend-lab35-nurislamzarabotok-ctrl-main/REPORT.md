# Report, lab 35

**Name:** Nurislam
**Group:** PO-25

## Links

- My `ci` PR (with the red and the green check): `ci` branch merged into `main`
- My `v1.1` PR: `v1.1` branch merged into `main`
- Release v1.1.0: tag `v1.1.0`
- My live address: `https://live-auction-nurislam.onrender.com`

## Red and green

Which test failed when `/health` said `"fine"`? Copy its name and the `assert` line from the GitHub log:

```
FAILED tests/test_1_basics.py::test_health
assert r.json().get("status") == "ok"
```

How many seconds did the green run take on GitHub?

~35 s

## The gate

| # | What happened | `/health` version | `/health` commit |
|---|---|---|---|
| 1 | After lab 34 code arrived here | - (1.0.0 in OpenAPI) | initial commit |
| 2 | After the `v1.1` PR was merged | 1.1.0 | v1.1.0 commit |
| 3 | After the rollback | 1.0.0 | previous commit |
| 4 | After Deploy latest commit | 1.1.0 | v1.1.0 commit |

## Questions

You merge a PR whose tests are red on `main`. What does Render do, and what do users see? Two sentences.

With Auto-Deploy set to **After CI Checks Pass**, Render skips deploying the failing commit because the GitHub Actions check is red. Users keep seeing the last green deployed version without any downtime or broken code.

Your v1.2.0 removes the `bio` field from the users table with a migration, and then you roll back to v1.1.0. What breaks, and why? Two sentences.

A Render rollback only switches the application code back to v1.1.0 and does not undo the database migration. Because the v1.1.0 `User` model still queries `users.bio` while that column no longer exists in Postgres, database queries on `users` fail with an undefined column error (500).

Next fix to your API: which number of the version changes, and why? (bug fix / new route / a field renamed)

- Bug fix: PATCH changes (`1.1.0` -> `1.1.1`) because behavior is fixed without adding features or breaking clients.
- New route: MINOR changes (`1.1.0` -> `1.2.0`) because new functionality is added while staying backward-compatible.
- Field renamed: MAJOR changes (`1.1.0` -> `2.0.0`) because it breaks existing clients expecting the old field name (so a new `/api/v2` is introduced).
