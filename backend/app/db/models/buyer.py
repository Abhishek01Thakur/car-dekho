"""Buyer-facing models: profiles, recommendations, conversation & comparison."""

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

from app.db.base import Base, TimestampMixin, UUIDMixin


class BuyerProfile(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "buyer_profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    traits: Mapped[dict | None] = mapped_column(JSONB)
    preferences: Mapped[dict | None] = mapped_column(JSONB)

    user = relationship("User", back_populates="buyer_profiles")
    recommendations: Mapped[list[Recommendation]] = relationship(
        back_populates="buyer_profile", cascade="all, delete-orphan"
    )


class Recommendation(UUIDMixin, Base):
    __tablename__ = "recommendations"

    buyer_profile_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("buyer_profiles.id", ondelete="CASCADE"),
        index=True,
    )
    car_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("cars.id", ondelete="CASCADE"), index=True
    )
    match_score: Mapped[int] = mapped_column(Integer)
    reasons: Mapped[list | None] = mapped_column(JSONB)
    pros: Mapped[list | None] = mapped_column(JSONB)
    cons: Mapped[list | None] = mapped_column(JSONB)
    expected_ownership_cost: Mapped[float | None] = mapped_column(Numeric(14, 2))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    buyer_profile: Mapped[BuyerProfile] = relationship(back_populates="recommendations")


class ConversationHistory(UUIDMixin, Base):
    __tablename__ = "conversation_history"

    session_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("user_sessions.id", ondelete="CASCADE"),
        index=True,
    )
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    role: Mapped[str] = mapped_column(String(20))  # user | assistant | system
    message: Mapped[str] = mapped_column(Text)
    intent: Mapped[str | None] = mapped_column(String(60))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class ComparisonHistory(UUIDMixin, Base):
    __tablename__ = "comparison_history"

    user_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    car_ids: Mapped[list | None] = mapped_column(JSONB)
    verdict: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
