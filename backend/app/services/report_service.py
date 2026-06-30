"""Assemble a buyer report from stored profile, recommendations, and comparisons."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import BuyerProfile, ComparisonHistory, Recommendation


async def assemble_report(db: AsyncSession, user_id: uuid.UUID) -> dict[str, Any]:
    profile = await db.scalar(
        select(BuyerProfile)
        .where(BuyerProfile.user_id == user_id)
        .order_by(BuyerProfile.updated_at.desc())
    )
    sections: dict[str, Any] = {
        "buyer_profile": None,
        "recommendations": [],
        "comparison": None,
        "ownership_cost": None,
    }
    if profile is None:
        return sections

    sections["buyer_profile"] = {
        "traits": profile.traits or [],
        "preferences": profile.preferences or {},
    }

    recs = list(
        await db.scalars(
            select(Recommendation)
            .where(Recommendation.buyer_profile_id == profile.id)
            .order_by(
                Recommendation.created_at.desc(), Recommendation.match_score.desc()
            )
            .limit(5)
        )
    )
    sections["recommendations"] = [
        {
            "car_id": str(r.car_id),
            "match_score": r.match_score,
            "reasons": r.reasons or [],
            "pros": r.pros or [],
            "cons": r.cons or [],
            "expected_ownership_cost": (
                float(r.expected_ownership_cost)
                if r.expected_ownership_cost is not None
                else None
            ),
        }
        for r in recs
    ]
    if recs:
        sections["ownership_cost"] = {
            "five_year_total": sections["recommendations"][0][
                "expected_ownership_cost"
            ],
            "currency": "INR",
        }

    comparison = await db.scalar(
        select(ComparisonHistory)
        .where(ComparisonHistory.user_id == user_id)
        .order_by(ComparisonHistory.created_at.desc())
    )
    if comparison is not None:
        sections["comparison"] = {
            "car_ids": comparison.car_ids,
            "verdict": comparison.verdict,
        }
    return sections


def render_markdown(sections: dict[str, Any]) -> str:
    """Deterministic markdown rendering (LLM prose is layered by the Celery task)."""
    lines = ["# CarCompass AI — Buyer Report", ""]
    bp = sections.get("buyer_profile")
    if bp:
        lines += ["## Buyer Profile", f"- Traits: {', '.join(bp['traits'])}", ""]
        for k, v in (bp.get("preferences") or {}).items():
            lines.append(f"- {k}: {v}")
        lines.append("")
    lines.append("## Recommendations")
    for i, r in enumerate(sections.get("recommendations", []), 1):
        lines.append(f"### {i}. Car {r['car_id']} — match {r['match_score']}/100")
        if r["reasons"]:
            lines.append(f"- Why: {'; '.join(r['reasons'])}")
        if r["pros"]:
            lines.append(f"- Pros: {'; '.join(r['pros'])}")
        if r["cons"]:
            lines.append(f"- Cons: {'; '.join(r['cons'])}")
        lines.append("")
    comp = sections.get("comparison")
    if comp:
        lines += ["## Comparison", f"{comp.get('verdict', '')}", ""]
    return "\n".join(lines)
