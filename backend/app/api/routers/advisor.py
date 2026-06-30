"""Conversation, persona, and recommendation endpoints (authenticated)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.agents import AgentContext
from app.ai.pipeline import run_chat_turn, run_recommendation
from app.api.deps import get_current_user
from app.db.models import BuyerProfile, Recommendation, User
from app.db.session import get_db
from app.schemas.ai import (
    ChatRequest,
    ChatResponse,
    PersonaRequest,
    PersonaResponse,
    RecommendationItem,
    RecommendRequest,
    RecommendResponse,
)
from app.services.persona_service import ensure_chat_session, upsert_profile

router = APIRouter(tags=["advisor"])


@router.post("/chat", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    session = await ensure_chat_session(db, current_user.id, payload.session_id)

    # Seed the turn with everything learned so far so the advisor doesn't re-ask
    # already-answered questions. The latest profile holds the accumulated slots.
    existing = await db.scalar(
        select(BuyerProfile)
        .where(BuyerProfile.user_id == current_user.id)
        .order_by(BuyerProfile.updated_at.desc())
    )
    persona: dict = dict(existing.preferences or {}) if existing else {}
    if current_user.city and "city" not in persona:
        persona["city"] = current_user.city

    ctx = AgentContext(
        db=db,
        session_id=str(session.id),
        user_id=str(current_user.id),
        persona=persona,
    )
    result = await run_chat_turn(ctx, session.id, payload.message)

    # Persist any requirements learned this turn onto the buyer profile.
    if result["persona_updates"]:
        await upsert_profile(db, current_user.id, result["persona_updates"])
    return ChatResponse(
        reply=result["reply"],
        intent=result["intent"],
        persona_updates=result["persona_updates"],
        session_id=session.id,
    )


@router.post("/persona", response_model=PersonaResponse)
async def build_persona(
    payload: PersonaRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    prefs = dict(payload.preferences)
    if current_user.city and "city" not in prefs:
        prefs["city"] = current_user.city
    profile = await upsert_profile(db, current_user.id, prefs)
    return PersonaResponse(
        buyer_profile_id=profile.id,
        traits=profile.traits or [],
        derived_preferences=profile.preferences or {},
    )


@router.post("/recommend", response_model=RecommendResponse)
async def recommend(
    payload: RecommendRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile: BuyerProfile | None = None
    if payload.buyer_profile_id is not None:
        profile = await db.get(BuyerProfile, payload.buyer_profile_id)
    if profile is None:
        profile = await db.scalar(
            select(BuyerProfile)
            .where(BuyerProfile.user_id == current_user.id)
            .order_by(BuyerProfile.updated_at.desc())
        )
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No buyer profile found. Build one via /persona or /chat first.",
        )

    ctx = AgentContext(
        db=db,
        persona=dict(profile.preferences or {}),
        session_id=str(payload.session_id) if payload.session_id else None,
        user_id=str(current_user.id),
    )
    recs = await run_recommendation(ctx, limit=payload.limit)

    all_ids = [r["car_id"] for r in recs]
    items: list[RecommendationItem] = []
    for r in recs:
        alternatives = [cid for cid in all_ids if cid != r["car_id"]]
        db.add(
            Recommendation(
                buyer_profile_id=profile.id,
                car_id=r["car_id"],
                match_score=r["match_score"],
                reasons=r.get("reasons"),
                pros=r.get("pros"),
                cons=r.get("cons"),
                expected_ownership_cost=(
                    (r.get("expected_ownership_cost") or {}).get("five_year_total")
                ),
            )
        )
        items.append(
            RecommendationItem(
                car_id=r["car_id"],
                match_score=r["match_score"],
                reasons=r.get("reasons", []),
                pros=r.get("pros", []),
                cons=r.get("cons", []),
                suitable_for=r.get("suitable_for", []),
                unsuitable_for=r.get("unsuitable_for", []),
                expected_ownership_cost=r.get("expected_ownership_cost"),
                alternatives=alternatives,
            )
        )
    await db.commit()
    return RecommendResponse(recommendations=items)
