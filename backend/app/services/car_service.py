"""Car catalog read + structured search.

Structured filters here are the same hard filters the AI pipeline applies before
semantic search (``docs/architecture.md`` §2). In particular, ``city`` enforces
business rule #2 — cars not available in the user's city are excluded.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Car


@dataclass
class CarFilters:
    brand: str | None = None
    body_type: str | None = None
    fuel: str | None = None
    min_price: float | None = None
    max_price: float | None = None
    city: str | None = None
    q: str | None = None


def _apply_filters(stmt, f: CarFilters):
    if f.brand:
        stmt = stmt.where(Car.brand.ilike(f.brand))
    if f.body_type:
        stmt = stmt.where(Car.body_type.ilike(f.body_type))
    if f.fuel:
        stmt = stmt.where(Car.fuel.ilike(f.fuel))
    if f.min_price is not None:
        stmt = stmt.where(Car.base_price >= f.min_price)
    if f.max_price is not None:
        stmt = stmt.where(Car.base_price <= f.max_price)
    if f.city:
        # JSONB array containment: available_cities @> '["<city>"]'
        stmt = stmt.where(Car.available_cities.contains([f.city]))
    if f.q:
        like = f"%{f.q}%"
        stmt = stmt.where(or_(Car.brand.ilike(like), Car.model.ilike(like)))
    return stmt


async def list_cars(
    db: AsyncSession, filters: CarFilters, offset: int, limit: int
) -> tuple[list[Car], int]:
    base = _apply_filters(select(Car), filters)

    total = await db.scalar(
        select(func.count()).select_from(base.order_by(None).subquery())
    )
    rows = await db.scalars(
        base.order_by(Car.base_price.asc()).offset(offset).limit(limit)
    )
    return list(rows), int(total or 0)


async def get_car(db: AsyncSession, car_id: uuid.UUID) -> Car | None:
    stmt = (
        select(Car)
        .where(Car.id == car_id)
        .options(selectinload(Car.variants), selectinload(Car.ownership_costs))
    )
    return await db.scalar(stmt)
