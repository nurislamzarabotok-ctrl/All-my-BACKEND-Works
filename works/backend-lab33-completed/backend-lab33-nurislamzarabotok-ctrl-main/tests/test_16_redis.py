"""Lab 33: Redis cache and rate limits in Redis.

Run: pytest tests/test_16_redis.py
"""
import uuid

import pytest
from sqlalchemy import event

import service
from tests.conftest import ITEMS, PASSWORD, sign_up
from tests.test_4_live import address, join

ACTIONS = service.ACTIONS


@pytest.fixture
def cache():
    try:
        from app.cache import cache
    except ImportError:
        pytest.fail("app/cache.py with cache = connect() is missing")
    return cache


@pytest.fixture
def user(client):
    person = sign_up(client)
    assert person.headers, "POST /users or POST /auth/token does not work yet"
    return person


def get(client, url, **kw):
    r = client.get(url, **kw)
    assert r.status_code == 200, f"GET {url} gave {r.status_code}: {r.text}"
    return r


class CountQueries:
    """Counts SQL statements sent to the database inside a with-block."""

    def __enter__(self):
        from app.database import engine

        self.engine, self.count = engine, 0
        event.listen(engine, "before_cursor_execute", self.add)
        return self

    def add(self, *args):
        self.count += 1

    def __exit__(self, *exc):
        event.remove(self.engine, "before_cursor_execute", self.add)


# ---- Part A: the client --------------------------------------------------------

def test_cache_answers(cache):
    assert cache.ping(), "cache.ping() must answer True"


def test_health_says_redis_ok(client):
    r = get(client, "/health")
    assert r.json().get("redis") == "ok", f"/health must say redis ok: {r.json()}"


# ---- Part B: one item ----------------------------------------------------------

def test_item_miss_then_hit(client, make_item):
    item = make_item()
    url = f"{ITEMS}/{item['id']}"
    first, second = get(client, url), get(client, url)
    assert first.headers.get("X-Cache") == "MISS", "the first GET must say X-Cache: MISS"
    assert second.headers.get("X-Cache") == "HIT", "the second GET must say X-Cache: HIT"
    assert first.json() == second.json(), "a HIT must give the same answer as the MISS"


def test_item_key_and_ttl(client, cache, make_item):
    item = make_item()
    get(client, f"{ITEMS}/{item['id']}")
    key = f"{service.ITEMS}:{item['id']}"
    assert cache.exists(key), f"the cached item must be under the key {key!r}"
    assert 0 < cache.ttl(key) <= 60, f"cached answers must expire: set(..., ex=60). TTL now {cache.ttl(key)}"


def test_hit_does_not_touch_the_database(client, make_item):
    item = make_item()
    url = f"{ITEMS}/{item['id']}"
    get(client, url)
    with CountQueries() as queries:
        get(client, url)
    assert queries.count == 0, f"a HIT sent {queries.count} SQL statements: return the cached answer before find_..."


def test_missing_item_is_still_404(client):
    assert client.get(f"{ITEMS}/999999").status_code == 404
    assert client.get(f"{ITEMS}/999999").status_code == 404, "never cache a 404"


# ---- Part C: forget on change ----------------------------------------------------

def test_patch_forgets(client, user, make_item):
    item = make_item()
    url = f"{ITEMS}/{item['id']}"
    get(client, url)
    get(client, url)
    r = client.patch(url, json=service.CHANGE_ITEM, headers=user.headers)
    assert r.status_code == 200, r.text
    after = get(client, url)
    assert after.headers.get("X-Cache") == "MISS", "after PATCH the next GET must read the database again"
    assert all(after.json().get(k) == v for k, v in service.CHANGE_ITEM.items()), f"GET still gives the old item: {after.json()}"


def test_delete_forgets(client, user):
    r = client.post(ITEMS, json=service.NEW_ITEM, headers=user.headers)
    url = f"{ITEMS}/{r.json()['id']}"
    get(client, url)
    assert client.delete(url, headers=user.headers).status_code == 204
    assert client.get(url).status_code == 404, "a deleted item must not come back from the cache"


# ---- Part D: the list of actions ------------------------------------------------------

def test_actions_miss_then_hit(client, cache, make_item):
    item = make_item()
    url = f"{ITEMS}/{item['id']}/{ACTIONS}"
    assert get(client, url).headers.get("X-Cache") == "MISS"
    assert get(client, url).headers.get("X-Cache") == "HIT", f"GET .../{ACTIONS} must be cached too"
    assert 0 < cache.ttl(f"{service.ITEMS}:{item['id']}:{ACTIONS}") <= 60, (
        f"the key must be {service.ITEMS}:<id>:{ACTIONS} with a TTL"
    )


def test_new_action_forgets_the_list(client, user, make_item):
    item = make_item()
    url = f"{ITEMS}/{item['id']}/{ACTIONS}"
    assert get(client, url).json() == []
    get(client, url)
    assert client.post(url, json=service.NEW_ACTION, headers=user.headers).status_code == 201
    after = get(client, url)
    assert len(after.json()) == 1, f"after POST the list must have the new {service.ACTION}: got {after.json()}"


def test_websocket_action_forgets_the_list(client, user, make_item):
    item = make_item()
    url = f"{ITEMS}/{item['id']}/{ACTIONS}"
    get(client, url)
    get(client, url)
    with client.websocket_connect(address(item["id"], user)) as ws:
        join(ws)
        ws.send_json(service.NEW_ACTION)
        ws.receive_json()
    assert len(get(client, url).json()) == 1, f"a {service.ACTION} from the WebSocket must forget the cached list too"


# ---- Part E: limits in Redis ------------------------------------------------------------

def test_login_failures_are_in_redis(client, cache):
    name = "u" + uuid.uuid4().hex[:8]
    client.post("/users", json={"name": name, "password": PASSWORD})
    client.post("/auth/token", data={"username": name, "password": "wrong-password"})
    keys = [k for k in cache.scan_iter("limit:*") if name in k]
    assert keys, f"the failed login of {name} must be counted in Redis under limit:...: keys {list(cache.scan_iter('limit:*'))[:5]}"


def test_two_limiters_share_counts():
    """Two server processes = two RateLimiter objects. With Redis they see the same hits."""
    from app.limits import RateLimiter

    key = uuid.uuid4().hex
    first, second = RateLimiter(2, 10, name="shared"), RateLimiter(2, 10, name="shared")
    first.hit(key)
    first.hit(key)
    assert second.wait(key) >= 1, "the second limiter must see the hits of the first: keep the hits in Redis"


def test_limit_keys_expire(client, cache):
    name = "u" + uuid.uuid4().hex[:8]
    client.post("/users", json={"name": name, "password": PASSWORD})
    client.post("/auth/token", data={"username": name, "password": "wrong-password"})
    key = next((k for k in cache.scan_iter("limit:*") if name in k), None)
    assert key, "no limit:... key for this login: see test_login_failures_are_in_redis"
    assert 0 < cache.pttl(key) <= 60_000, "a limit key must expire by itself: pexpire after zadd"
