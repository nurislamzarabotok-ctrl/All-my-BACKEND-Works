"""Shared Redis client (uses fakeredis locally when REDIS_URL is empty)."""
import redis

from app.config import settings


def connect() -> redis.Redis:
    if settings.redis_url:
        return redis.Redis.from_url(settings.redis_url, decode_responses=True)
    from fakeredis import FakeRedis

    return FakeRedis(decode_responses=True)


cache = connect()
