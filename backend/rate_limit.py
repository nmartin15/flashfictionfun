"""In-memory rate limiting middleware (single-process only)."""
from collections import defaultdict
from time import time

from fastapi import Request
from fastapi.responses import JSONResponse


def create_rate_limit_middleware(
    enabled: bool,
    max_requests: int,
    window_seconds: int,
    skip_paths: frozenset[str] | None = None,
):
    """
    Build an ASGI middleware callable that enforces a simple IP rate limit.

    Uses an in-memory store — fine for local/demo; use Redis for multi-instance.
    """
    store: dict[str, list[float]] = defaultdict(list)
    skip = skip_paths or frozenset({"/api/health", "/docs", "/redoc", "/openapi.json"})

    async def rate_limit_middleware(request: Request, call_next):
        if not enabled:
            return await call_next(request)

        if request.url.path in skip:
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        current_time = time()

        store[client_ip] = [
            ts for ts in store[client_ip] if current_time - ts < window_seconds
        ]

        if len(store[client_ip]) >= max_requests:
            return JSONResponse(
                status_code=429,
                content={
                    "detail": (
                        f"Rate limit exceeded. Maximum {max_requests} "
                        f"requests per {window_seconds} seconds."
                    )
                },
            )

        store[client_ip].append(current_time)
        return await call_next(request)

    return rate_limit_middleware
