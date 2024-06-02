from __future__ import annotations

from dataclasses import dataclass, field
from time import time


@dataclass(slots=True)
class Endpoint:
    name: str
    base_url: str
    api_key: str
    weight: int = 1
    timeout_seconds: float = 60.0
    max_failures: int = 3
    cooldown_seconds: float = 30.0

    failure_count: int = 0
    blocked_until: float = 0.0
    served_requests: int = 0

    def available(self, now: float | None = None) -> bool:
        now = now if now is not None else time()
        return now >= self.blocked_until

    def mark_success(self) -> None:
        self.failure_count = 0
        self.served_requests += 1

    def mark_failure(self, now: float | None = None) -> None:
        now = now if now is not None else time()
        self.failure_count += 1
        if self.failure_count >= self.max_failures:
            self.blocked_until = now + self.cooldown_seconds
            self.failure_count = 0
