import asyncio

from app.realtime import ConnectionManager


class FakeSocket:
    """Stands in for a WebSocket: remembers what was sent to it."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.accepted = False
        self.sent: list[dict] = []

    async def accept(self) -> None:
        self.accepted = True

    async def send_json(self, data: dict) -> None:
        self.sent.append(data)


# M1: connect, disconnect, broadcast

def test_connect_accepts_and_remembers_the_room():
    manager, aida = ConnectionManager(), FakeSocket("aida")

    asyncio.run(manager.connect(1, aida))

    assert aida.accepted
    assert manager.rooms == {1: {aida}}


def test_broadcast_reaches_only_that_room():
    manager = ConnectionManager()
    aida, timur, dana = FakeSocket("aida"), FakeSocket("timur"), FakeSocket("dana")
    asyncio.run(manager.connect(1, aida))
    asyncio.run(manager.connect(1, timur))
    asyncio.run(manager.connect(2, dana))

    asyncio.run(manager.broadcast(1, {"text": "hi"}))

    assert aida.sent == [{"text": "hi"}]
    assert timur.sent == [{"text": "hi"}]
    assert dana.sent == []


def test_disconnect_removes_and_forgets_an_empty_room():
    manager = ConnectionManager()
    aida, timur = FakeSocket("aida"), FakeSocket("timur")
    asyncio.run(manager.connect(1, aida))
    asyncio.run(manager.connect(1, timur))

    manager.disconnect(1, aida)
    assert manager.rooms == {1: {timur}}
    manager.disconnect(1, timur)
    assert manager.rooms == {}


def test_disconnect_twice_is_harmless():
    manager, aida = ConnectionManager(), FakeSocket("aida")
    asyncio.run(manager.connect(1, aida))

    manager.disconnect(1, aida)
    manager.disconnect(1, aida)

    assert manager.rooms == {}


def test_broadcast_to_an_empty_room_does_nothing():
    asyncio.run(ConnectionManager().broadcast(7, {"text": "anyone?"}))
