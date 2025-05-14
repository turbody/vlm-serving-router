from __future__ import annotations

import httpx

from .models import Endpoint


async def proxy_chat_completion(endpoint: Endpoint, payload: dict) -> tuple[int, dict]:
    url = endpoint.base_url.rstrip("/") + "/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {endpoint.api_key}",
        "Content-Type": "application/json",
    }

    async with httpx.AsyncClient(timeout=endpoint.timeout_seconds) as client:
        resp = await client.post(url, json=payload, headers=headers)

    try:
        body = resp.json()
    except ValueError:
        body = {"raw": resp.text}
    return resp.status_code, body
