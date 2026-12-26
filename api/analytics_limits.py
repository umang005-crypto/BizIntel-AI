"""Thread-safe analytics API limits for a single worker."""

import os
import time
import math
from collections import deque
from threading import Lock

from fastapi import HTTPException


LIMITS = {
    "generate": 5,
    "execute": 10,
    "insights": 3,
    "embed": 3,
}

AI_OPERATIONS = {"generate", "insights", "embed"}

USER_DAILY_LIMIT = int(
    os.getenv("AI_USER_DAILY_LIMIT", "30")
)

GLOBAL_DAILY_LIMIT = int(
    os.getenv("AI_GLOBAL_DAILY_LIMIT", "100")
)

MAX_BUCKETS = 10000

_buckets = {}
_lock = Lock()


def enforce_analytics_limit(user_id, operation):
    if operation not in LIMITS:
        raise ValueError("Unknown analytics operation")

    now = time.monotonic()

    rules = [
        (
            (str(user_id), operation),
            LIMITS[operation],
            60,
        )
    ]

    if operation in AI_OPERATIONS:
        rules.extend([
            (
                (str(user_id), "daily_ai"),
                USER_DAILY_LIMIT,
                86400,
            ),
            (
                ("global", "daily_ai"),
                GLOBAL_DAILY_LIMIT,
                86400,
            ),
        ])

    with _lock:

        for key, (events, window) in list(_buckets.items()):
            while events and events[0] <= now - window:
                events.popleft()

            if not events:
                del _buckets[key]

        missing = sum(
            key not in _buckets
            for key, _, _ in rules
        )

        if len(_buckets) + missing > MAX_BUCKETS:
            raise HTTPException(
                status_code=503,
                detail="Request capacity reached."
            )

        for key, limit, window in rules:
            events = _buckets.get(key, (deque(), window))[0]

            if limit <= 0 or len(events) >= limit:
                retry = (
                    max(1, math.ceil(events[0] + window - now))
                    if events else window
                )

                raise HTTPException(
                    status_code=429,
                    detail="Usage limit reached. Please try again later.",
                    headers={"Retry-After": str(retry)},
                )

        for key, _, window in rules:
            if key not in _buckets:
                _buckets[key] = (deque(), window)

            _buckets[key][0].append(now)
