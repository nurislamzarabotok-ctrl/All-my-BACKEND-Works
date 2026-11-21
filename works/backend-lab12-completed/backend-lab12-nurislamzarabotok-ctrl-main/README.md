# Lab 12: Messages in chat.db

Lab 11 moved users and rooms into `chat.db`. This repository starts from its solution and adds the messages: a table with two foreign keys, relationships on both sides, and answers that carry the author inside each message.

The routes are the ones from lab 08, `/rooms/{room_id}/messages` with the query parameters of lab 07. The Bruno collection is the lab 08 collection with one more check. The deck is `backend-33-one-to-many` (PDF in the group chat).

If you are stuck for more than five minutes:

1. Read [Troubleshooting](#troubleshooting).
2. Open the deck slide that the TODO names.
3. Ask your neighbour.
4. Write down where you stopped in `REPORT.md`, and go on.

**In class: M1 and M2 in the first 20 minutes, M3 in the next 10.** Commit after each milestone.

## Run it

macOS / Linux:

```bash
git clone https://github.com/kilc-po25/backend-lab12-YOUR-USERNAME.git
cd backend-lab12-YOUR-USERNAME
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
fastapi dev app/main.py
```

Windows PowerShell:

```powershell
git clone https://github.com/kilc-po25/backend-lab12-YOUR-USERNAME.git
cd backend-lab12-YOUR-USERNAME
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
fastapi dev app/main.py
```

`pytest` uses `test.db`, emptied before every test. At the start: `4 failed, 13 passed, 15 errors`. The 13 are the user and room tests of lab 11 and four model tests.

| File | Its job | Milestone |
|---|---|---|
| `app/models.py` | `Message`, and `messages` on `User` and `Room` | M1 |
| `app/schemas.py` | the field `author` in `MessageOut` | M2 |
| `app/routers/messages.py` | `list_messages`, `create_message` | M2 |
| `app/routers/messages.py` | `get_message_in_room`, `patch_message`, `delete_message` | M3 |
| everything else | as in lab 11, plus `/stats` | do not change |

## M1: the model and the relationships (deck slides 5 to 8)

In `app/models.py`:

- `Message`: `room_id` with `ForeignKey("rooms.id")`, `user_id` with `ForeignKey("users.id")`, `text`, `pinned` with `default=False`, and the relationships `room` and `author`.
- `Room.messages` and `User.messages`: lists, with `back_populates` naming the attribute on `Message`.

`pytest`: `17 passed, 15 errors`. The errors are in `test_room_messages.py`: its `setup_function` posts messages, and `create_message` is not written yet.

## M2: the nested answer, the list and a new message (deck slides 9 to 11)

1. `MessageOut` gets `author: UserOut`.
2. `create_message`: the room or 404, the user found by name or `UserNotFound(payload.author)`, `ChatFull` when `len(room.messages)` reaches `MAX_MESSAGES`, then `Message(room=room, author=user, text=payload.text)`, add, commit, refresh.
3. `list_messages`: the first `select` and the ordering with `limit` and `offset`. The filters in between are given.

`pytest`: `27 passed, 5 failed`.

## M3: one message (deck slide 12)

`get_message_in_room` finds a message only in its own room: room missing gives `RoomNotFound`, message missing or in another room gives `MessageNotFound`. Then `patch_message` (`setattr` for each field of `model_dump(exclude_unset=True)`) and `delete_message` (`session.delete`).

`pytest`: `32 passed`.

## Bruno

Stop the server, **delete `chat.db`**, start the server, run the collection: 26 requests, all green.

## Troubleshooting

| You see | Cause |
|---|---|
| `NoReferencedTableError: ... could not find table 'room'` | `ForeignKey("room.id")`: the table is `rooms` |
| `InvalidRequestError: Mapper 'Mapper[Message(messages)]' has no property 'rooms'` | a `back_populates` names an attribute that does not exist on the other class |
| `InvalidRequestError: ... has no property 'author'` | `User` has `back_populates="author"`, but `Message` has no `author` yet |
| 500 and `ResponseValidationError` with `('response', 'author')` | `author: str` in `MessageOut`: write `author: UserOut` |
| `AttributeError: 'str' object has no attribute '_sa_instance_state'` | `Message(author=payload.author)`: pass the `User` object, not the name |
| 404 `user_not_found` for a message | the author is not a user: create the user first |
| `GET /rooms/1/messages/3` answers 200 | `get_message_in_room` does not compare `message.room_id` with `room_id` |
| Bruno request 01 answers 409 | `chat.db` still has the last run: delete it and restart the server |

## Hand in

Commit after each milestone, fill in `REPORT.md`, push. The last commit before the deadline is graded.
