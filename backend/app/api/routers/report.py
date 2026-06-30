"""Report endpoint (authenticated).

``GET /report`` assembles a JSON report synchronously from stored data (fast,
within budget) and best-effort enqueues a Celery task to render and store a
downloadable artifact. If the broker is unavailable the request still succeeds
with the inline report.
"""

from __future__ import annotations

from typing import Any, Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.models import User
from app.db.session import get_db
from app.services.report_service import assemble_report, render_markdown

router = APIRouter(tags=["report"])


class ReportResponse(BaseModel):
    sections: dict[str, Any]
    markdown: str | None = None
    artifact_task_id: str | None = None


@router.get("/report", response_model=ReportResponse)
async def get_report(
    format: Literal["json", "pdf", "md"] = Query("json"),
    session_id: str | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    sections = await assemble_report(db, current_user.id)
    markdown = render_markdown(sections) if format in ("md", "pdf") else None

    task_id: str | None = None
    if format in ("md", "pdf"):
        try:
            from app.tasks.report import generate_report

            task_id = generate_report.delay(str(current_user.id), format).id
        except Exception:  # noqa: BLE001 — broker down; inline report still returned.
            task_id = None

    return ReportResponse(
        sections=sections, markdown=markdown, artifact_task_id=task_id
    )
