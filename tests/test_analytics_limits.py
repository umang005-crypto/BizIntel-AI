from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from fastapi import HTTPException

from api import analytics_limits as limits


@pytest.fixture(autouse=True)
def reset_limiter(monkeypatch):
    limits._buckets.clear()

    monkeypatch.setattr(limits, "USER_DAILY_LIMIT", 30)
    monkeypatch.setattr(limits, "GLOBAL_DAILY_LIMIT", 100)

    yield

    limits._buckets.clear()


def assert_blocked(user_id, operation):
    with pytest.raises(HTTPException) as exc:
        limits.enforce_analytics_limit(user_id, operation)

    assert exc.value.status_code == 429
    assert int(exc.value.headers["Retry-After"]) > 0


@pytest.mark.parametrize("operation,maximum", [
    ("generate", 5),
    ("execute", 10),
    ("insights", 3),
    ("embed", 3),
])
def test_operation_limits(operation, maximum):
    for _ in range(maximum):
        limits.enforce_analytics_limit(1, operation)

    assert_blocked(1, operation)


def test_user_isolation():
    for _ in range(5):
        limits.enforce_analytics_limit(1, "generate")

    assert_blocked(1, "generate")

    limits.enforce_analytics_limit(2, "generate")


def test_shared_daily_user_quota(monkeypatch):
    monkeypatch.setattr(limits, "USER_DAILY_LIMIT", 3)

    limits.enforce_analytics_limit(1, "generate")
    limits.enforce_analytics_limit(1, "insights")
    limits.enforce_analytics_limit(1, "embed")

    assert_blocked(1, "generate")
    assert_blocked(1, "insights")

    limits.enforce_analytics_limit(2, "generate")


def test_global_ai_budget(monkeypatch):
    monkeypatch.setattr(limits, "GLOBAL_DAILY_LIMIT", 3)

    for user_id in range(3):
        limits.enforce_analytics_limit(user_id, "generate")

    assert_blocked(99, "generate")
    assert_blocked(99, "embed")


def test_execution_does_not_consume_ai_quota(monkeypatch):
    monkeypatch.setattr(limits, "USER_DAILY_LIMIT", 1)

    for _ in range(10):
        limits.enforce_analytics_limit(1, "execute")

    limits.enforce_analytics_limit(1, "generate")

    assert_blocked(1, "generate")


def test_minute_window_expiration(monkeypatch):
    clock = [1000.0]

    monkeypatch.setattr(
        limits.time, "monotonic", lambda: clock[0]
    )

    for _ in range(5):
        limits.enforce_analytics_limit(1, "generate")

    assert_blocked(1, "generate")

    clock[0] += 61

    limits.enforce_analytics_limit(1, "generate")


def test_daily_window_expiration(monkeypatch):
    clock = [1000.0]

    monkeypatch.setattr(
        limits.time, "monotonic", lambda: clock[0]
    )

    monkeypatch.setattr(limits, "USER_DAILY_LIMIT", 1)

    limits.enforce_analytics_limit(1, "generate")

    clock[0] += 3600

    assert_blocked(1, "generate")

    clock[0] += 86400

    limits.enforce_analytics_limit(1, "generate")


def test_concurrent_requests_cannot_bypass_limit():
    barrier = Barrier(20)

    def attempt(_):
        barrier.wait(timeout=10)

        try:
            limits.enforce_analytics_limit(1, "generate")
            return True
        except HTTPException as exc:
            assert exc.status_code == 429
            return False

    with ThreadPoolExecutor(max_workers=20) as pool:
        results = list(pool.map(attempt, range(20)))

    assert results.count(True) == 5
    assert results.count(False) == 15


def test_rejected_requests_do_not_consume_global_budget(
    monkeypatch
):
    monkeypatch.setattr(limits, "GLOBAL_DAILY_LIMIT", 6)

    for _ in range(5):
        limits.enforce_analytics_limit(1, "generate")

    for _ in range(10):
        assert_blocked(1, "generate")

    limits.enforce_analytics_limit(2, "generate")

    assert_blocked(3, "generate")


def test_unknown_operation_rejected():
    with pytest.raises(ValueError):
        limits.enforce_analytics_limit(1, "unknown")
