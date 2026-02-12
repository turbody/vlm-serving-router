# vlm-serving-router

A minimal **OpenAI-compatible routing layer** for multimodal model serving.

## Why this repo

During VLM experiments, one endpoint often saturates or fails under image-heavy traffic.
This project provides a practical router for:
- weighted scheduling across multiple providers/endpoints
- simple circuit breaker behavior (cooldown after repeated failures)
- drop-in compatibility with `/v1/chat/completions`

## Features

- Weighted round-robin endpoint selection
- Per-endpoint failure tracking and cooldown
- Health/status endpoint for observability
- Config-driven endpoint registration (YAML)
- FastAPI implementation with minimal moving parts

## Quick start

```bash
cd vlm-serving-router
python -m pip install -e .
cp config/endpoints.example.yaml config/endpoints.yaml
vrouter --config config/endpoints.yaml --port 8090
```

Health check:

```bash
python scripts/healthcheck.py --url http://127.0.0.1:8090/health
```

## Request flow

1. Router picks an available endpoint by weight.
2. Request is proxied to endpoint `/v1/chat/completions`.
3. Success resets failure counter.
4. Consecutive failures trigger temporary cooldown.
5. Router retries other endpoints.

## Future extensions

- adaptive routing from latency EWMA
- token/cost-aware policy
- request logging and tracing hooks

## License

MIT
