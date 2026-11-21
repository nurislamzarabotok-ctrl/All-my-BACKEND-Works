import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from app.deps import get_db
from app.main import app
from app.security import create_access_token
from tests.db import PASSWORD, bearer, fresh_db, get_test_db

client = TestClient(app)
AIDA = create_access_token("Aida")
TIMUR = create_access_token("Timur")


def setup_function():
    # Aida and Timur; room 1 "general", room 2 "homework"; no messages yet
    fresh_db()
    app.dependency_overrides[get_db] = get_test_db
    for name in ["Aida", "Timur"]:
        client.post("/users", json={"name": name, "password": PASSWORD})
    client.post("/rooms", json={"title": "general"})
    client.post("/rooms", json={"title": "homework"})


def teardown_function():
    app.dependency_overrides.clear()


def join(ws) -> dict:
    """Read the two events that open every connection: history, then our own join."""
    history = ws.receive_json()
    assert history["type"] == "history"
    joined = ws.receive_json()
    assert joined["type"] == "join"
    return history


# Given: who may connect

def test_no_token_is_closed_with_1008():
    with pytest.raises(WebSocketDisconnect) as closed:
        with client.websocket_connect("/ws/rooms/1"):
            pass
    assert closed.value.code == 1008


def test_unknown_room_is_closed_with_1008():
    with pytest.raises(WebSocketDisconnect) as closed:
        with client.websocket_connect(f"/ws/rooms/99?token={AIDA}"):
            pass
    assert closed.value.code == 1008


# M1 + given code: join and leave reach everyone in the room

def test_join_tells_who_is_online():
    with client.websocket_connect(f"/ws/rooms/1?token={AIDA}") as aida:
        join(aida)
        with client.websocket_connect(f"/ws/rooms/1?token={TIMUR}") as timur:
            join(timur)
            assert aida.receive_json() == {"type": "join", "room_id": 1, "user": "Timur", "online": 2}


def test_leave_is_sent_to_the_others():
    with client.websocket_connect(f"/ws/rooms/1?token={AIDA}") as aida:
        join(aida)
        with client.websocket_connect(f"/ws/rooms/1?token={TIMUR}") as timur:
            join(timur)
            aida.receive_json()                      # Timur joined
        assert aida.receive_json() == {"type": "leave", "room_id": 1, "user": "Timur", "online": 1}


# M2: save, then send to everyone in the room

def test_message_reaches_everyone_in_the_room():
    with client.websocket_connect(f"/ws/rooms/1?token={AIDA}") as aida:
        join(aida)
        with client.websocket_connect(f"/ws/rooms/1?token={TIMUR}") as timur:
            join(timur)
            aida.receive_json()
            aida.send_json({"text": "  hello  "})
            event = {"type": "message", "room_id": 1, "id": 1, "author": "Aida", "text": "hello"}
            assert aida.receive_json() == event
            assert timur.receive_json() == event


def test_message_is_saved_in_the_database():
    with client.websocket_connect(f"/ws/rooms/1?token={TIMUR}") as timur:
        join(timur)
        timur.send_json({"text": "saved?"})
        timur.receive_json()
    messages = client.get("/rooms/1/messages").json()
    assert [(m["author"]["name"], m["text"]) for m in messages] == [("Timur", "saved?")]


def test_other_rooms_do_not_hear_it():
    with client.websocket_connect(f"/ws/rooms/2?token={AIDA}") as aida:
        join(aida)
        with client.websocket_connect(f"/ws/rooms/1?token={TIMUR}") as timur:
            join(timur)
            timur.send_json({"text": "only general"})
            timur.receive_json()
            aida.send_json({"text": "only homework"})
            assert aida.receive_json()["text"] == "only homework"     # not Timur's message


def test_bad_text_gets_an_error_only():
    with client.websocket_connect(f"/ws/rooms/1?token={AIDA}") as aida:
        join(aida)
        aida.send_json({"text": "   "})
        assert aida.receive_json() == {"type": "error", "detail": "text must be 1 to 500 characters"}
        aida.send_json({"text": "x" * 501})
        assert aida.receive_json()["type"] == "error"
    assert client.get("/rooms/1/messages").json() == []


# M3: history for a newcomer

def test_history_is_empty_in_a_new_room():
    with client.websocket_connect(f"/ws/rooms/1?token={AIDA}") as aida:
        assert join(aida) == {"type": "history", "room_id": 1, "messages": []}


def test_history_shows_earlier_messages_oldest_first():
    headers = bearer(client, "Aida")
    for text in ["one", "two", "three"]:
        client.post("/rooms/1/messages", json={"text": text}, headers=headers)
    client.post("/rooms/2/messages", json={"text": "elsewhere"}, headers=headers)

    with client.websocket_connect(f"/ws/rooms/1?token={TIMUR}") as timur:
        history = join(timur)

    assert [m["text"] for m in history["messages"]] == ["one", "two", "three"]
    assert history["messages"][0] == {"type": "message", "room_id": 1, "id": 1, "author": "Aida", "text": "one"}


def test_history_keeps_only_the_last_20():
    headers = bearer(client, "Aida")
    for n in range(1, 26):
        client.post("/rooms/1/messages", json={"text": f"m{n}"}, headers=headers)

    with client.websocket_connect(f"/ws/rooms/1?token={AIDA}") as aida:
        texts = [m["text"] for m in join(aida)["messages"]]

    assert texts == [f"m{n}" for n in range(6, 26)]
