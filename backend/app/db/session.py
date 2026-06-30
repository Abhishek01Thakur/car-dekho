"""Request-scoped database session dependency."""

from __future__ import annotations

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import SessionLocal


async def get_db() -> AsyncGenerator[AsyncSession]:
    """Yield a database session, rolling back on error and always closing."""
    async with SessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
