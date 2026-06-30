"""Celery application.

Long-running work (report rendering, bulk review summarization) runs here so it
never blocks request handlers (CLAUDE.md performance constraint). Broker and
result backend are Redis.

Run:  celery -A app.worker worker --loglevel=info
"""

from __future__ import annotations

from celery import Celery

from app.config import settings

celery_app = Celery(
    "carcompass",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.tasks.report", "app.tasks.reviews"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_track_started=True,
    task_time_limit=300,
)
