"""Redis cache helpers and key builders (docs/architecture.md §4).

TTL tiers:
- popular cars         : long       (POPULAR_TTL)
- car details          : medium     (DETAIL_TTL)
- recommendations      : short, keyed by persona hash (RECS_TTL)
- embeddings           : long (stored in Qdrant; cache only lookups)
- conversation context : session-scoped (SESSION_TTL)

All helpers degrade gracefully: if Redis is unreachable they act as a no-op so a
cache outage never breaks a request.
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

from app.config import settings

POPULAR_TTL = 3600
DETAIL_TTL = 600
RECS_TTL = 120
SESSION_TTL = 1800

_redis = None


def get_redis():
    global _redis
    if _redis is None:
        import redis.asyncio as aioredis

        _redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    return _redis


def car_detail_key(car_id: str) -> str:
    return f"car:detail:{car_id}"


def recommendations_key(persona: dict[str, Any]) -> str:
    digest = hashlib.sha256(
        json.dumps(persona, sort_keys=True, default=str).encode()
    ).hexdigest()[:16]
    return f"recs:{digest}"


def conversation_key(session_id: str) -> str:
    return f"conv:{session_id}"


async def cache_get_json(key: str) -> Any | None:
    try:
        raw = await get_redis().get(key)
    except Exception:  # noqa: BLE001 — treat any cache error as a miss.
        return None
    return json.loads(raw) if raw else None


async def cache_set_json(key: str, value: Any, ttl: int) -> None:
    try:
        await get_redis().set(key, json.dumps(value, default=str), ex=ttl)
    except Exception:  # noqa: BLE001 — never let a cache write fail a request.
        return


async def cache_invalidate(key: str) -> None:
    try:
        await get_redis().delete(key)
    except Exception:  # noqa: BLE001
        return
