"""Fixed-window rate limiting middleware.

Uses Redis (INCR + EXPIRE) so the limit is shared across instances; falls back
to an in-process counter if Redis is unavailable. Keyed by client IP + minute
bucket. Returns HTTP 429 once the per-minute budget is exceeded.
"""

from __future__ import annotations

import time

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from app.config import settings
from app.core.cache import get_redis

# In-process fallback: {bucket_key: count}
_local_counts: dict[str, int] = {}
_local_bucket: int = 0


class RateLimitMiddleware(BaseHTTPMiddleware):
    EXEMPT_PREFIXES = ("/health", "/docs", "/openapi", "/redoc")

    async def dispatch(self, request: Request, call_next):
        if request.url.path.startswith(self.EXEMPT_PREFIXES):
            return await call_next(request)

        limit = settings.rate_limit_per_minute
        bucket = int(time.time() // 60)
        client = request.client.host if request.client else "anonymous"
        key = f"ratelimit:{client}:{bucket}"

        count = await self._increment(key, bucket)
        if count > limit:
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Try again shortly."},
                headers={"Retry-After": "60"},
            )
        return await call_next(request)

    async def _increment(self, key: str, bucket: int) -> int:
        try:
            redis = get_redis()
            count = await redis.incr(key)
            if count == 1:
                await redis.expire(key, 60)
            return int(count)
        except Exception:  # noqa: BLE001 — fall back to in-process counting.
            return _local_increment(key, bucket)


def _local_increment(key: str, bucket: int) -> int:
    global _local_bucket, _local_counts
    if bucket != _local_bucket:
        _local_bucket = bucket
        _local_counts = {}
    _local_counts[key] = _local_counts.get(key, 0) + 1
    return _local_counts[key]
