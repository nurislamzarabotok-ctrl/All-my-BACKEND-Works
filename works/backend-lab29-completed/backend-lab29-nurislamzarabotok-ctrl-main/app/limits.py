"""Rate limits kept in memory: a queue of hit timestamps for every key."""
import math
import time
from collections import defaultdict, deque

from app.config import settings


class RateLimiter:
    def __init__(self, times: int, seconds: float):
        self.times = times
        self.seconds = seconds
        self.hits: dict[str, deque[float]] = defaultdict(deque)

    def wait(self, key: str) -> int:
        now = time.monotonic()
        hits = self.hits[key]
        while hits and hits[0] <= now - self.seconds:
            hits.popleft()
        if len(hits) < self.times:
            return 0
        return math.ceil(hits[0] + self.seconds - now)

    def hit(self, key: str) -> None:
        self.hits[key].append(time.monotonic())

    def reset(self, key: str) -> None:
        self.hits.pop(key, None)


login_limiter = RateLimiter(settings.login_attempts, 60)
action_limiter = RateLimiter(settings.actions_per_minute, 60)
