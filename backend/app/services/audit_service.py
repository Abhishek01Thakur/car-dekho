"""Audit-trail writes (docs/technical-requirements.md security section)."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import AuditLog


async def record(
    db: AsyncSession,
    action: str,
    user_id: uuid.UUID | None = None,
    metadata: dict[str, Any] | None = None,
) -> None:
    db.add(AuditLog(user_id=user_id, action=action, audit_metadata=metadata))
    await db.commit()
