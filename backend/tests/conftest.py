"""Test fixtures.

DB-backed tests require Postgres. Set ``TEST_DATABASE_URL`` (async URL, e.g.
``postgresql+asyncpg://carcompass:carcompass@localhost:5432/carcompass_test``).
When it is unset or unreachable, the ``client`` fixture skips the test so the
pure-logic suite (scoring/security/contract) still runs anywhere.
"""

from __future__ import annotations

import os

import pytest
import pytest_asyncio

TEST_DB_URL = os.getenv("TEST_DATABASE_URL")


@pytest_asyncio.fixture
async def client():
    if not TEST_DB_URL:
        pytest.skip("TEST_DATABASE_URL not set — skipping DB-backed test")

    # Point settings at the test DB before importing app modules that bind engines.
    os.environ["DATABASE_URL"] = TEST_DB_URL
    from app.config import get_settings

    get_settings.cache_clear()

    from app.db import base as db_base
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

    engine = create_async_engine(TEST_DB_URL, future=True)
    try:
        async with engine.begin() as conn:
            import app.db.models  # noqa: F401 — register tables

            await conn.run_sync(db_base.Base.metadata.drop_all)
            await conn.run_sync(db_base.Base.metadata.create_all)
    except Exception as exc:  # noqa: BLE001
        pytest.skip(f"Test DB unreachable: {exc}")

    # Rebind the app's session factory to the test engine.
    db_base.engine = engine
    db_base.SessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False)

    from app.main import app
    from httpx import ASGITransport, AsyncClient

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    await engine.dispose()
