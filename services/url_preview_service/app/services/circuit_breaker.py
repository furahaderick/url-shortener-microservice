import time

from app.core.config import settings


class CircuitBreaker:
    """Per-domain breaker. In-memory, so each worker process has its own state.

    No lock needed: there are no awaits inside these methods, so they can't
    be interleaved by the event loop.
    """

    def __init__(self):
        self._state: dict[str, dict] = (
            {}
        )  # domain -> {"failures": int, "opened_at": float | None}

    def is_open(self, domain: str) -> bool:
        s = self._state.get(domain)
        if not s or s["opened_at"] is None:
            return False
        if time.monotonic() - s["opened_at"] >= settings.breaker_cooldown_seconds:
            # cooldown over: half-open, allow a trial request
            s["opened_at"] = None
            s["failures"] = settings.breaker_failure_threshold - 1
            return False
        return True

    def record_failure(self, domain: str):
        s = self._state.setdefault(domain, {"failures": 0, "opened_at": None})
        s["failures"] += 1
        if s["failures"] >= settings.breaker_failure_threshold:
            s["opened_at"] = time.monotonic()

    def record_success(self, domain: str):
        self._state.pop(domain, None)


breaker = CircuitBreaker()
