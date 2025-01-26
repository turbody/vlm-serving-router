from __future__ import annotations

from pathlib import Path

import yaml

from .models import Endpoint


def load_endpoints(path: str | Path) -> list[Endpoint]:
    content = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    endpoints = []
    for row in content.get("endpoints", []):
        endpoints.append(
            Endpoint(
                name=row["name"],
                base_url=row["base_url"],
                api_key=row.get("api_key", ""),
                weight=row.get("weight", 1),
                timeout_seconds=row.get("timeout_seconds", 60.0),
                max_failures=row.get("max_failures", 3),
                cooldown_seconds=row.get("cooldown_seconds", 30.0),
            )
        )
    return endpoints
