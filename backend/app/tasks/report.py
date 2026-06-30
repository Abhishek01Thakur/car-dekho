"""Async report generation task.

Assembles the report from the DB, optionally enriches the prose via the LLM
(Report prompt), renders markdown, and stores the artifact. Returns the locator.
"""

from __future__ import annotations

import asyncio
import uuid

from app.core.storage import save_report
from app.db.base import SessionLocal
from app.services.report_service import assemble_report, render_markdown
from app.worker import celery_app


async def _build(user_id: uuid.UUID, fmt: str) -> str:
    async with SessionLocal() as db:
        sections = await assemble_report(db, user_id)
    markdown = render_markdown(sections)

    # Optional LLM polish (Report prompt) when a key is configured.
    from app.config import settings

    if settings.openai_api_key or settings.gemini_api_key:
        try:
            import json

            from app.ai.prompts import REPORT_PROMPT, SYSTEM_PROMPT
            from app.ai.provider import get_provider

            prose = await get_provider().complete(
                SYSTEM_PROMPT, REPORT_PROMPT.format(sections=json.dumps(sections))
            )
            if prose.strip():
                markdown = prose
        except Exception:  # noqa: BLE001 — fall back to deterministic markdown.
            pass

    name = f"report-{user_id}.{ 'md' if fmt != 'pdf' else 'pdf' }"
    return save_report(name, markdown)


@celery_app.task(name="reports.generate")
def generate_report(user_id: str, fmt: str = "md") -> str:
    """Celery entrypoint — returns the stored artifact locator."""
    return asyncio.run(_build(uuid.UUID(user_id), fmt))
