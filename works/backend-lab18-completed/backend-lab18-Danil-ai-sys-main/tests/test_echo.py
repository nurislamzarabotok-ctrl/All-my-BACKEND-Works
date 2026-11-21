import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from app.main import app

client = TestClient(app)


# M2: accept, say welcome, answer every text, let the client leave

def test_echo_answers_each_text():
    with client.websocket_connect("/ws/echo") as ws:
        ws.receive_text()                      # the welcome (M3)
        ws.send_text("hello")
        assert ws.receive_text() == "echo: hello"
        ws.send_text("Сәлем")
        assert ws.receive_text() == "echo: Сәлем"


def test_one_connection_many_messages():
    with client.websocket_connect("/ws/echo") as ws:
        ws.receive_text()
        for n in range(5):
            ws.send_text(str(n))
        assert [ws.receive_text() for _ in range(5)] == [f"echo: {n}" for n in range(5)]


def test_two_clients_do_not_mix():
    with client.websocket_connect("/ws/echo") as aida, client.websocket_connect("/ws/echo") as timur:
        aida.receive_text()
        timur.receive_text()
        aida.send_text("from Aida")
        timur.send_text("from Timur")
        assert timur.receive_text() == "echo: from Timur"
        assert aida.receive_text() == "echo: from Aida"


def test_server_says_welcome_first():
    with client.websocket_connect("/ws/echo") as ws:
        assert ws.receive_text() == "welcome"


def test_client_can_leave_without_bye():
    with client.websocket_connect("/ws/echo") as ws:
        ws.receive_text()
        ws.send_text("hi")
        ws.receive_text()
    # leaving the with block closes the client side; the server must not crash
    with client.websocket_connect("/ws/echo") as ws:
        assert ws.receive_text() == "welcome"


def test_plain_get_is_not_a_websocket():
    assert client.get("/ws/echo").status_code == 404


# M3: two rules: "bye" and an empty text

def test_bye_closes_the_connection_normally():
    with client.websocket_connect("/ws/echo") as ws:
        ws.receive_text()
        ws.send_text("bye")
        with pytest.raises(WebSocketDisconnect) as closed:
            ws.receive_text()
        assert closed.value.code == 1000


def test_empty_text_gets_a_reply():
    with client.websocket_connect("/ws/echo") as ws:
        ws.receive_text()
        ws.send_text("   ")
        assert ws.receive_text() == "empty message"
        ws.send_text("still here")
        assert ws.receive_text() == "echo: still here"
