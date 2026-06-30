"""Car catalog endpoints (public reads)."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import Pagination
from app.core.cache import DETAIL_TTL, cache_get_json, cache_set_json, car_detail_key
from app.db.session import get_db
from app.schemas.car import CarDetailOut, CarListResponse, CarOut
from app.services.car_service import CarFilters, get_car, list_cars

router = APIRouter(prefix="/cars", tags=["cars"])


def _filters(
    brand: str | None = None,
    body_type: str | None = None,
    fuel: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    city: str | None = None,
    q: str | None = None,
) -> CarFilters:
    return CarFilters(
        brand=brand,
        body_type=body_type,
        fuel=fuel,
        min_price=min_price,
        max_price=max_price,
        city=city,
        q=q,
    )


@router.get("", response_model=CarListResponse)
async def list_all(
    pagination: Pagination = Depends(),
    filters: CarFilters = Depends(_filters),
    db: AsyncSession = Depends(get_db),
):
    items, total = await list_cars(db, filters, pagination.offset, pagination.limit)
    return CarListResponse(
        items=[CarOut.model_validate(c) for c in items],
        page=pagination.page,
        page_size=pagination.page_size,
        total=total,
    )


@router.get("/search", response_model=CarListResponse)
async def search(
    q: str = Query(..., description="Natural-language or keyword query"),
    pagination: Pagination = Depends(),
    filters: CarFilters = Depends(_filters),
    db: AsyncSession = Depends(get_db),
):
    # Phase 3: structured keyword search. Phase 5 layers Qdrant semantic search.
    filters.q = q
    items, total = await list_cars(db, filters, pagination.offset, pagination.limit)
    return CarListResponse(
        items=[CarOut.model_validate(c) for c in items],
        page=pagination.page,
        page_size=pagination.page_size,
        total=total,
    )


@router.get("/{car_id}", response_model=CarDetailOut)
async def detail(car_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    key = car_detail_key(str(car_id))
    cached = await cache_get_json(key)
    if cached is not None:
        return CarDetailOut.model_validate(cached)

    car = await get_car(db, car_id)
    if car is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Car not found"
        )
    out = CarDetailOut.model_validate(car)
    await cache_set_json(key, out.model_dump(mode="json"), DETAIL_TTL)
    return out
