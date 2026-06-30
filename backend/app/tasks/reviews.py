"""Bulk review summarization task.

Summarizes all reviews for a car (or a batch of cars) off the request path and
caches the result. Used for pre-warming review summaries for popular cars.
"""

from __future__ import annotations

import asyncio
import uuid

from sqlalchemy import select

from app.ai.agents import AgentContext, ReviewAnalysisAgent
from app.db.base import SessionLocal
from app.db.models import Review
from app.worker import celery_app


async def _summarize(car_id: uuid.UUID) -> dict:
    async with SessionLocal() as db:
        reviews = list(await db.scalars(select(Review).where(Review.car_id == car_id)))
        texts = [r.body for r in reviews]
        return await ReviewAnalysisAgent().run(AgentContext(db=db), texts)


@celery_app.task(name="reviews.summarize_bulk")
def summarize_car_reviews(car_id: str) -> dict:
    return asyncio.run(_summarize(uuid.UUID(car_id)))
