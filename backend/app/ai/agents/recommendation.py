"""Recommendation and Explanation agents.

The Recommendation Agent gathers candidates via structured (hard-filter) search,
optionally narrows/orders via vector search, scores them with the authoritative
weighted engine, then hands the ranked set to the Explanation Agent. The LLM
explains; it never re-ranks.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.ai.agents.base import AgentContext
from app.ai.prompts import RECOMMENDATION_PROMPT, SYSTEM_PROMPT
from app.ai.scoring import (
    Candidate,
    ScoredCandidate,
    build_candidate,
    score_candidates,
    top_n,
)
from app.config import settings
from app.db.models import Car


def _review_sentiment(car: Car) -> float | None:
    if not getattr(car, "reviews", None):
        return None
    avg = sum(r.rating for r in car.reviews) / len(car.reviews)
    return max(0.0, min(1.0, avg / 5.0))


async def gather_candidates(
    db: AsyncSession, persona: dict[str, Any]
) -> tuple[list[Candidate], dict[str, Car]]:
    """Structured search — the hard filters that run BEFORE scoring/LLM."""
    stmt = select(Car).options(
        selectinload(Car.reviews),
        selectinload(Car.ownership_costs),
        selectinload(Car.variants),
    )
    if persona.get("budget_max") is not None:
        stmt = stmt.where(Car.base_price <= persona["budget_max"])
    if persona.get("fuel"):
        stmt = stmt.where(Car.fuel.ilike(persona["fuel"]))
    if persona.get("city"):
        stmt = stmt.where(Car.available_cities.contains([persona["city"]]))

    cars = list(await db.scalars(stmt))
    by_id = {str(c.id): c for c in cars}
    candidates = [build_candidate(c, _review_sentiment(c)) for c in cars]
    return candidates, by_id


class RecommendationAgent:
    async def run(
        self, ctx: AgentContext, limit: int = 5
    ) -> tuple[list[ScoredCandidate], dict[str, Car]]:
        candidates, by_id = await gather_candidates(ctx.db, ctx.persona)
        scored = score_candidates(ctx.persona, candidates)  # business rules enforced
        return top_n(scored, limit), by_id


class ExplanationAgent:
    """Produce reasons / pros / cons / suitability over the SCORED candidates."""

    async def run(
        self,
        ctx: AgentContext,
        scored: list[ScoredCandidate],
        cars: dict[str, Car],
    ) -> list[dict[str, Any]]:
        if ctx.llm_available and scored:
            payload = [
                {
                    "car_id": s.car_id,
                    "match_score": s.match_score,
                    "brand": cars[s.car_id].brand,
                    "model": cars[s.car_id].model,
                    "breakdown": s.breakdown,
                }
                for s in scored
                if s.car_id in cars
            ]
            user = RECOMMENDATION_PROMPT.format(
                persona=json.dumps(ctx.persona), candidates=json.dumps(payload)
            )
            coro = ctx.provider.complete_json(SYSTEM_PROMPT, user)
            try:
                # Bound the call so a slow local model falls back instead of hanging.
                data = await asyncio.wait_for(
                    coro, settings.llm_request_timeout or None
                )
            except TimeoutError:
                data = {}
            recs = data.get("recommendations")
            if recs:
                return _merge_scores(recs, scored, cars)

        return [_deterministic_explanation(s, cars.get(s.car_id)) for s in scored]


def _merge_scores(recs, scored, cars) -> list[dict[str, Any]]:
    score_by_id = {s.car_id: s.match_score for s in scored}
    out = []
    for r in recs:
        cid = r.get("car_id")
        if cid not in cars:
            continue
        r["match_score"] = score_by_id.get(
            cid, r.get("match_score", 0)
        )  # authoritative
        r["expected_ownership_cost"] = _ownership(cars[cid])
        out.append(r)
    return out or [_deterministic_explanation(s, cars.get(s.car_id)) for s in scored]


def _ownership(car: Car | None) -> dict[str, Any] | None:
    if car and getattr(car, "ownership_costs", None):
        return {
            "five_year_total": float(car.ownership_costs[0].five_year_total),
            "currency": "INR",
        }
    return None


def _deterministic_explanation(s: ScoredCandidate, car: Car | None) -> dict[str, Any]:
    b = s.breakdown
    reasons, pros, cons = [], [], []
    if car is not None:
        if b.get("budget", 0) >= 0.4:
            reasons.append("Comfortably within your budget")
        if b.get("safety", 0) >= 0.8:
            pros.append(f"{car.safety_rating}-star safety rating")
        elif b.get("safety", 1) < 0.6:
            cons.append("Below-average safety rating")
        if b.get("review", 0) >= 0.75:
            pros.append("Strong owner/expert reviews")
        if b.get("ownership", 0) >= 0.6:
            pros.append("Low 5-year ownership cost")
        elif b.get("ownership", 1) < 0.4:
            cons.append("Higher running/ownership cost")
    return {
        "car_id": s.car_id,
        "match_score": s.match_score,
        "reasons": reasons or ["Best overall fit for your stated needs"],
        "pros": pros or ["Balanced choice across your priorities"],
        "cons": cons or ["No major drawbacks for your profile"],
        "suitable_for": [],
        "unsuitable_for": [],
        "expected_ownership_cost": _ownership(car),
    }
