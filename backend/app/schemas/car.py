"""Car catalog schemas."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CarVariantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    price: float
    tier: str
    feature_diff: dict | None = None


class OwnershipCostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    fuel_cost: float
    insurance: float
    maintenance: float
    service: float
    depreciation: float
    five_year_total: float
    annual_running_km: int


class CarOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    brand: str
    model: str
    body_type: str
    fuel: str
    transmission: str
    safety_rating: int
    base_price: float
    mileage: float
    seats: int
    resale_value: float | None = None
    features: dict | None = None
    dimensions: dict | None = None
    available_cities: list | None = None
    created_at: datetime


class CarDetailOut(CarOut):
    variants: list[CarVariantOut] = []
    ownership_costs: list[OwnershipCostOut] = []


class CarListResponse(BaseModel):
    items: list[CarOut]
    page: int
    page_size: int
    total: int
