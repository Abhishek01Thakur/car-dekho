"""Buyer-persona building: derive traits from preferences and persist profiles.

A chat "session" reuses a ``user_sessions`` row (the schema ties
``conversation_history.session_id`` → ``user_sessions.id``). ``ensure_chat_session``
finds or creates one for the user so conversation turns have a valid FK target.
"""

from __future__ import annotations

import secrets
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import BuyerProfile, UserSession


async def ensure_chat_session(
    db: AsyncSession, user_id: uuid.UUID, session_id: uuid.UUID | None
) -> UserSession:
    if session_id is not None:
        existing = await db.get(UserSession, session_id)
        if existing is not None and existing.user_id == user_id:
            return existing
    session = UserSession(
        user_id=user_id,
        refresh_token_hash=f"chat:{secrets.token_hex(16)}",
        expires_at=datetime.now(UTC) + timedelta(days=30),
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session


def derive_traits(preferences: dict[str, Any]) -> list[str]:
    """Map raw preferences to human-readable persona traits."""
    traits: list[str] = []
    budget = preferences.get("budget_max")
    if budget is not None and budget <= 800000:
        traits.append("Budget Conscious")
    if preferences.get("safety_priority"):
        traits.append("Safety Focused")
    if preferences.get("city"):
        traits.append("City Driver")
    if (
        preferences.get("future_family_plans")
        or (preferences.get("family_size") or 0) >= 4
    ):
        traits.append("Family Friendly")
    if (preferences.get("annual_running_km") or 0) >= 15000:
        traits.append("High Mileage Driver")
    if (preferences.get("fuel") or "").lower() == "electric" or preferences.get(
        "charging_available"
    ):
        traits.append("EV Inclined")
    return traits or ["Exploring Options"]


async def upsert_profile(
    db: AsyncSession,
    user_id: uuid.UUID,
    preferences: dict[str, Any],
    profile_id: uuid.UUID | None = None,
) -> BuyerProfile:
    profile: BuyerProfile | None = None
    if profile_id is not None:
        profile = await db.get(BuyerProfile, profile_id)
    if profile is None:
        profile = await db.scalar(
            select(BuyerProfile)
            .where(BuyerProfile.user_id == user_id)
            .order_by(BuyerProfile.updated_at.desc())
        )

    merged = dict(profile.preferences or {}) if profile else {}
    merged.update({k: v for k, v in preferences.items() if v is not None})
    traits = derive_traits(merged)

    if profile is None:
        profile = BuyerProfile(user_id=user_id, preferences=merged, traits=traits)
        db.add(profile)
    else:
        profile.preferences = merged
        profile.traits = traits
        db.add(profile)
    await db.commit()
    await db.refresh(profile)
    return profile
