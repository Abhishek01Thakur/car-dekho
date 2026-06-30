"""Qdrant vector store wrapper.

Two collections, keyed by the corresponding Postgres row id:
- ``cars``    — one vector per car (brand/model/specs/features text).
- ``reviews`` — one vector per review chunk for RAG grounding.

SDK imported lazily so this module imports without Qdrant running.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from app.ai.embeddings import EMBEDDING_DIM
from app.config import settings

CARS_COLLECTION = "cars"
REVIEWS_COLLECTION = "reviews"

_client = None


def get_client():
    global _client
    if _client is None:
        from qdrant_client import AsyncQdrantClient

        _client = AsyncQdrantClient(url=settings.qdrant_url)
    return _client


@dataclass
class VectorHit:
    id: str
    score: float
    payload: dict


async def ensure_collections() -> None:
    from qdrant_client.models import Distance, VectorParams

    client = get_client()
    existing = {c.name for c in (await client.get_collections()).collections}
    for name in (CARS_COLLECTION, REVIEWS_COLLECTION):
        if name not in existing:
            await client.create_collection(
                collection_name=name,
                vectors_config=VectorParams(
                    size=EMBEDDING_DIM, distance=Distance.COSINE
                ),
            )


async def upsert(collection: str, point_id: str, vector: list[float], payload: dict):
    from qdrant_client.models import PointStruct

    client = get_client()
    await client.upsert(
        collection_name=collection,
        points=[PointStruct(id=point_id, vector=vector, payload=payload)],
    )


async def search(
    collection: str,
    vector: list[float],
    limit: int = 10,
    car_ids: list[uuid.UUID] | None = None,
) -> list[VectorHit]:
    """Semantic search, optionally restricted to a candidate set of car ids.

    Restricting to ``car_ids`` is how the pipeline keeps vector search *inside*
    the structured-filter candidate set, so business rules are never bypassed.
    """
    from qdrant_client.models import FieldCondition, Filter, MatchAny

    client = get_client()
    flt = None
    if car_ids:
        flt = Filter(
            must=[
                FieldCondition(
                    key="car_id", match=MatchAny(any=[str(c) for c in car_ids])
                )
            ]
        )
    results = await client.search(
        collection_name=collection, query_vector=vector, limit=limit, query_filter=flt
    )
    return [
        VectorHit(id=str(r.id), score=r.score, payload=r.payload or {}) for r in results
    ]
