from __future__ import annotations

from collections import deque
from time import time

from .models import Endpoint


class WeightedEndpointRouter:
    """Weighted round-robin with circuit-breaker style cooldown."""

    def __init__(self, endpoints: list[Endpoint]) -> None:
        if not endpoints:
            raise ValueError("At least one endpoint is required")

        self.endpoints = {ep.name: ep for ep in endpoints}
        schedule: list[str] = []
        for ep in endpoints:
            schedule.extend([ep.name] * max(1, ep.weight))
        self.schedule = deque(schedule)

    def pick(self) -> Endpoint:
        now = time()
        attempts = len(self.schedule)

        for _ in range(attempts):
            name = self.schedule[0]
            self.schedule.rotate(-1)
            ep = self.endpoints[name]
            if ep.available(now=now):
                return ep

        raise RuntimeError("No healthy endpoints are available")

    def report_success(self, endpoint_name: str) -> None:
        self.endpoints[endpoint_name].mark_success()

    def report_failure(self, endpoint_name: str) -> None:
        self.endpoints[endpoint_name].mark_failure()

    def status(self) -> list[dict[str, str | int | float | bool]]:
        now = time()
        rows: list[dict[str, str | int | float | bool]] = []
        for ep in self.endpoints.values():
            rows.append(
                {
                    "name": ep.name,
                    "base_url": ep.base_url,
                    "available": ep.available(now),
                    "served_requests": ep.served_requests,
                    "blocked_until": ep.blocked_until,
                }
            )
        return rows
