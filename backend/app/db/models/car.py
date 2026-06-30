"""Car catalog models: cars, variants, reviews, ownership cost."""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, UUIDMixin


class Car(UUIDMixin, Base):
    __tablename__ = "cars"

    brand: Mapped[str] = mapped_column(String(120), index=True)
    model: Mapped[str] = mapped_column(String(120), index=True)
    body_type: Mapped[str] = mapped_column(String(60), index=True)
    fuel: Mapped[str] = mapped_column(String(40), index=True)
    transmission: Mapped[str] = mapped_column(String(40))
    safety_rating: Mapped[int] = mapped_column(Integer, default=0)
    base_price: Mapped[float] = mapped_column(Numeric(14, 2), index=True)
    mileage: Mapped[float] = mapped_column(Numeric(8, 2))
    seats: Mapped[int] = mapped_column(Integer, default=5)
    resale_value: Mapped[float | None] = mapped_column(Numeric(5, 2))
    features: Mapped[dict | None] = mapped_column(JSONB)
    dimensions: Mapped[dict | None] = mapped_column(JSONB)
    # Cities where this car is available — drives business rule #2 (city exclusion).
    available_cities: Mapped[list | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    variants: Mapped[list[CarVariant]] = relationship(
        back_populates="car", cascade="all, delete-orphan"
    )
    reviews: Mapped[list[Review]] = relationship(
        back_populates="car", cascade="all, delete-orphan"
    )
    ownership_costs: Mapped[list[OwnershipCost]] = relationship(
        back_populates="car", cascade="all, delete-orphan"
    )


class CarVariant(UUIDMixin, Base):
    __tablename__ = "car_variants"

    car_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("cars.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(120))
    price: Mapped[float] = mapped_column(Numeric(14, 2))
    tier: Mapped[str] = mapped_column(String(40))  # budget | value | luxury
    feature_diff: Mapped[dict | None] = mapped_column(JSONB)

    car: Mapped[Car] = relationship(back_populates="variants")


class Review(UUIDMixin, Base):
    __tablename__ = "reviews"

    car_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("cars.id", ondelete="CASCADE"), index=True
    )
    rating: Mapped[int] = mapped_column(Integer)
    body: Mapped[str] = mapped_column(Text)
    source: Mapped[str | None] = mapped_column(String(120))
    review_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    car: Mapped[Car] = relationship(back_populates="reviews")


class OwnershipCost(UUIDMixin, Base):
    __tablename__ = "ownership_cost"

    car_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("cars.id", ondelete="CASCADE"), index=True
    )
    variant_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("car_variants.id", ondelete="CASCADE")
    )
    fuel_cost: Mapped[float] = mapped_column(Numeric(14, 2), default=0)
    insurance: Mapped[float] = mapped_column(Numeric(14, 2), default=0)
    maintenance: Mapped[float] = mapped_column(Numeric(14, 2), default=0)
    service: Mapped[float] = mapped_column(Numeric(14, 2), default=0)
    depreciation: Mapped[float] = mapped_column(Numeric(14, 2), default=0)
    five_year_total: Mapped[float] = mapped_column(Numeric(14, 2), default=0)
    annual_running_km: Mapped[int] = mapped_column(Integer, default=12000)

    car: Mapped[Car] = relationship(back_populates="ownership_costs")
