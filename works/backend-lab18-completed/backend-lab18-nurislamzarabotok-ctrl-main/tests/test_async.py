import inspect

from fastapi.testclient import TestClient

from app.main import app
from app.routers import slow

client = TestClient(app)


def test_sync_route_answers():
    assert client.get("/slow/sync", params={"seconds": 0.1}).json() == {"route": "sync", "slept": 0.1}


def test_seconds_has_a_limit():
    assert client.get("/slow/sync", params={"seconds": 10}).status_code == 422


# M1: the async route must not block the event loop.
# TestClient cannot show the waiting; tools/two_clients.py against the real server does.

def test_async_route_answers():
    assert client.get("/slow/async", params={"seconds": 0.1}).json() == {"route": "async", "slept": 0.1}


def test_async_route_is_a_coroutine():
    assert inspect.iscoroutinefunction(slow.slow_async)


def test_async_route_awaits_instead_of_blocking():
    source = inspect.getsource(slow.slow_async)

    assert "time.sleep" not in source
    assert "await asyncio.sleep" in source
