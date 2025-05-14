from __future__ import annotations

import argparse
import os
from functools import lru_cache

from fastapi import FastAPI, HTTPException

from .client import proxy_chat_completion
from .config import load_endpoints
from .router import WeightedEndpointRouter

app = FastAPI(title="vlm-serving-router", version="0.1.0")


@lru_cache(maxsize=1)
def get_router() -> WeightedEndpointRouter:
    config_path = os.environ.get("VROUTER_CONFIG", "config/endpoints.example.yaml")
    endpoints = load_endpoints(config_path)
    return WeightedEndpointRouter(endpoints)


@app.get("/health")
async def health() -> dict:
    router = get_router()
    return {"ok": True, "endpoints": router.status()}


@app.post("/v1/chat/completions")
async def chat_completions(payload: dict) -> dict:
    router = get_router()

    errors: list[dict] = []
    max_attempts = len(router.schedule)

    for _ in range(max_attempts):
        endpoint = router.pick()
        code, body = await proxy_chat_completion(endpoint, payload)
        if 200 <= code < 300:
            router.report_success(endpoint.name)
            return body

        router.report_failure(endpoint.name)
        errors.append({"endpoint": endpoint.name, "status": code, "body": body})

    raise HTTPException(status_code=503, detail={"message": "All endpoints failed", "errors": errors})


def cli() -> None:
    parser = argparse.ArgumentParser(description="Run VLM serving router")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8090)
    parser.add_argument("--config", default="config/endpoints.example.yaml")
    args = parser.parse_args()

    os.environ["VROUTER_CONFIG"] = args.config

    import uvicorn

    uvicorn.run("vrouter.server:app", host=args.host, port=args.port, reload=False)


if __name__ == "__main__":
    cli()
