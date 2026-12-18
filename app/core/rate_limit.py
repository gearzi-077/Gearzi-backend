# backend/app/core/rate_limit.py
import time
from collections import defaultdict, deque
from threading import Lock

from fastapi import HTTPException, status


class SlidingWindowLimiter:
    """
    Simple in-memory sliding-window rate limiter.
    Good enough for a single server instance (Render free/starter); if the API is
    scaled to several instances, move this to Redis.
    """

    def __init__(self, max_attempts: int, window_seconds: int):
        self.max_attempts = max_attempts
        self.window = window_seconds
        self._hits: dict[str, deque] = defaultdict(deque)
        self._lock = Lock()

    def check(self, key: str) -> None:
        now = time.monotonic()
        with self._lock:
            hits = self._hits[key]
            while hits and now - hits[0] > self.window:
                hits.popleft()
            if len(hits) >= self.max_attempts:
                retry_after = int(self.window - (now - hits[0])) + 1
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many attempts. Please try again in a few minutes.",
                    headers={"Retry-After": str(retry_after)},
                )
            hits.append(now)
            # Keep memory bounded
            if len(self._hits) > 10_000:
                for k in [k for k, v in self._hits.items() if not v or now - v[-1] > self.window]:
                    del self._hits[k]


# 10 login/signup attempts per key per 5 minutes
login_limiter = SlidingWindowLimiter(max_attempts=10, window_seconds=300)
