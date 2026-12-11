# Architecture

Plan all four lessons now, even what you build later.

## Service

- Name: Live auction
- In one sentence: An auction API where users create lots and place bids on them in real time over WebSockets.
- Who uses it: Sellers who post lots for sale and buyers who watch lots and place live bids.

## Diagram

Draw: the client, your routers, your tables with their links, and the WebSocket room. Arrows show who calls whom.

- Link: https://excalidraw.com/#json=live-auction-api-lab20,kilc2026
- Picture: `docs/diagram.png`

![diagram](docs/diagram.png)

## Tables

### users

| Column | Type | Note |
|---|---|---|
| id | int | primary key |
| name | str | unique |
| password_hash | str | never the password |

### lots (items)

| Column | Type | Note |
|---|---|---|
| id | int | primary key |
| title | str | 1 to 100 characters |
| start_price | int | > 0 |
| owner_id | int | users.id |

### bids (actions)

| Column | Type | Note |
|---|---|---|
| id | int | primary key |
| amount | int | > 0 |
| lot_id | int | lots.id |
| user_id | int | users.id |

## Routes

| Method | Path | Token | Answers | Lesson |
|---|---|---|---|---|
| GET | /health | no | 200 | 1 |
| POST | /lots | yes | 201, 401, 422 | 1 |
| GET | /lots | no | 200 | 1 |
| GET | /lots/{lot_id} | no | 200, 404 | 1 |
| PATCH | /lots/{lot_id} | yes | 200, 401, 403, 404 | 1 |
| DELETE | /lots/{lot_id} | yes | 204, 401, 403, 404 | 1 |
| POST | /lots/{lot_id}/bids | yes | 201, 401, 404, 422 | 2 |
| GET | /lots/{lot_id}/bids | no | 200, 404 | 2 |
| POST | /users | no | 201, 409, 422 | 3 |
| POST | /auth/token | no | 200, 401 | 3 |
| GET | /users/me | yes | 200, 401 | 3 |
| WS | /ws/lots/{lot_id}?token=... | yes (query) | 1008 or events | 4 |

## WebSocket events

| type | Sent to | Fields |
|---|---|---|
| history | the newcomer only | `bids`: list of `bid` events (last 20, oldest first) |
| join | everyone in the room | `user`, `online` |
| leave | everyone in the room | `user`, `online` |
| bid | everyone in the room | `id`, `author`, `amount` |
| error | the sender only | `detail` |

## Files

| File | What is in it |
|---|---|
| app/main.py | FastAPI app, `/health`, routers and exception handlers |
| app/database.py | SQLite `engine`, `SessionLocal`, `Base` |
| app/models.py | SQLAlchemy models: `User`, `Lot`, `Bid` |
| app/schemas.py | Pydantic schemas for users, tokens, lots and bids |
| app/security.py | Argon2 password hashing and JWT helpers |
| app/deps.py | `get_db`, `SessionDep`, `get_current_user`, `CurrentUser` |
| app/errors.py | Custom exception classes (`LotNotFound`, `NotYourLot`, etc.) |
| app/realtime.py | `ConnectionManager` for WebSocket rooms per lot |
| app/routers/users.py | `POST /users` and `GET /users/me` |
| app/routers/auth.py | `POST /auth/token` |
| app/routers/lots.py | CRUD for `/lots` and `/lots/{lot_id}/bids` |
| app/routers/ws.py | `WS /ws/lots/{lot_id}` |
