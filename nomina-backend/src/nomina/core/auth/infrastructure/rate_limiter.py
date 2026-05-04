"""Rate limiter pluggable: Redis SETEX en prod, in-memory en tests."""
from __future__ import annotations

import time
from collections import defaultdict, deque
from typing import Protocol


class RateLimiter(Protocol):
    def hit(self, key: str) -> bool: ...


class InMemoryRateLimiter:
    """10 hits / 5 min por key. Devuelve True si pasa, False si limita."""

    def __init__(self, max_hits: int = 10, window_seconds: int = 300) -> None:
        self.max = max_hits
        self.window = window_seconds
        self._buckets: dict[str, deque[float]] = defaultdict(deque)

    def hit(self, key: str) -> bool:
        now = time.monotonic()
        bucket = self._buckets[key]
        while bucket and now - bucket[0] > self.window:
            bucket.popleft()
        if len(bucket) >= self.max:
            return False
        bucket.append(now)
        return True
