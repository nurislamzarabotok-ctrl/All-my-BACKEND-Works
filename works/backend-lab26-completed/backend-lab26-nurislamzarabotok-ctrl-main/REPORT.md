# Report, lab 26

**Name:** Nurislam
**Group:** PO-25

## PR

- My `roles` PR: `roles` branch merged into `main`

## Who may do what

Check each line in `/docs` and write the status code you got: 200, 201, 204, 401 or 403.
"Someone else's item" means an item made by another user.

| Request | No token | user | admin |
|---|---|---|---|
| `GET` the item list | 200 | 200 | 200 |
| `POST` a new item | 401 | 201 | 201 |
| `PATCH` my own item | - | 200 | 200 |
| `PATCH` someone else's item | 401 | 403 | 403 |
| `DELETE` my own item | - | 204 | 204 |
| `DELETE` someone else's item | 401 | 403 | 204 |
| `GET /users` | 401 | 403 | 200 |
| `PATCH /users/{id}/role` | 401 | 403 | 200 |

## Check

`POST /users` with `"role": "admin"` in the body. What status did you get, and which line of your code gave it?

422 Unprocessable Entity, because `UserIn` in `app/schemas.py` has `model_config = ConfigDict(extra="forbid")`, which rejects any unknown field like `role`.

`boss` is logged in as admin. You run `python make_admin.py boss user`. `boss` calls `GET /users` again with the same token. What does `boss` get, and why? One sentence.

`boss` gets 403 Forbidden because `get_current_user` loads the `User` row from the database on every request and `require_admin` checks the current `user.role` from the database rather than a claim in the JWT.

Why does the delete route check "owner or admin" itself, instead of using `AdminUser`? One sentence.

`AdminUser` blocks normal users before the route runs, whereas deleting a lot requires fetching the lot from the database first to check whether the caller is either its owner (`lot.owner_id == user.id`) or an admin.
