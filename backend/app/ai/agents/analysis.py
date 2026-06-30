"""Review Analysis, Ownership Cost, Comparison, and Variant Advisor agents."""

from __future__ import annotations

import json
from typing import Any

from app.ai.agents.base import AgentContext
from app.ai.prompts import (
    COMPARISON_PROMPT,
    OWNERSHIP_PROMPT,
    REVIEW_PROMPT,
    SYSTEM_PROMPT,
)
from app.db.models import Car, OwnershipCost


class ReviewAnalysisAgent:
    """Summarize retrieved reviews — strictly grounded, no invented claims."""

    async def run(self, ctx: AgentContext, reviews: list[str]) -> dict[str, Any]:
        if not reviews:
            return {
                "positive": [],
                "negative": [],
                "common_complaints": [],
                "overall_sentiment": "No reviews available",
            }
        if ctx.llm_available:
            user = REVIEW_PROMPT.format(reviews=json.dumps(reviews))
            data = await ctx.provider.complete_json(SYSTEM_PROMPT, user)
            if data:
                return data
        # Fallback: no LLM — return raw grouping by length heuristic.
        return {
            "positive": reviews[:1],
            "negative": reviews[-1:] if len(reviews) > 1 else [],
            "common_complaints": [],
            "overall_sentiment": "Mixed (grounded summary unavailable offline)",
        }


class OwnershipCostAgent:
    """Compute / explain the 5-year ownership cost."""

    def compute(self, oc: OwnershipCost, annual_running_km: int | None = None) -> dict:
        return {
            "fuel_cost": float(oc.fuel_cost),
            "insurance": float(oc.insurance),
            "maintenance": float(oc.maintenance),
            "service": float(oc.service),
            "depreciation": float(oc.depreciation),
            "five_year_total": float(oc.five_year_total),
            "annual_running_km": annual_running_km or oc.annual_running_km,
            "currency": "INR",
        }

    async def explain(self, ctx: AgentContext, breakdown: dict) -> str:
        if ctx.llm_available:
            user = OWNERSHIP_PROMPT.format(ownership=json.dumps(breakdown))
            data = await ctx.provider.complete_json(SYSTEM_PROMPT, user)
            return data.get("summary", "")
        return (
            f"Estimated 5-year cost of ownership is "
            f"{breakdown['five_year_total']:.0f} {breakdown['currency']}, "
            f"driven mainly by depreciation and fuel."
        )


_COMPARE_DIMS = [
    "price",
    "mileage",
    "safety",
    "features",
    "dimensions",
    "performance",
    "maintenance",
    "resale",
    "ownership_cost",
]


class ComparisonAgent:
    async def run(
        self, ctx: AgentContext, cars: list[Car], persona: dict[str, Any]
    ) -> dict[str, Any]:
        rows = [
            {
                "car_id": str(c.id),
                "brand": c.brand,
                "model": c.model,
                "price": float(c.base_price),
                "mileage": float(c.mileage),
                "safety": c.safety_rating,
                "resale": float(c.resale_value) if c.resale_value is not None else None,
                "ownership_cost": (
                    float(c.ownership_costs[0].five_year_total)
                    if getattr(c, "ownership_costs", None)
                    else None
                ),
            }
            for c in cars
        ]
        verdict = _heuristic_verdict(rows)
        if ctx.llm_available:
            user = COMPARISON_PROMPT.format(
                persona=json.dumps(persona), cars=json.dumps(rows)
            )
            data = await ctx.provider.complete_json(SYSTEM_PROMPT, user)
            if data.get("verdict"):
                return {
                    "dimensions": data.get("dimensions", _COMPARE_DIMS),
                    "rows": data.get("rows", rows),
                    "verdict": data["verdict"],
                }
        return {"dimensions": _COMPARE_DIMS, "rows": rows, "verdict": verdict}


def _heuristic_verdict(rows: list[dict]) -> str:
    if not rows:
        return "No cars to compare."
    safest = max(rows, key=lambda r: r.get("safety") or 0)
    cheapest = min(rows, key=lambda r: r.get("price") or float("inf"))
    return (
        f"{safest['brand']} {safest['model']} leads on safety; "
        f"{cheapest['brand']} {cheapest['model']} is the most affordable."
    )


class VariantAdvisorAgent:
    """Recommend best-value / luxury / budget variants from feature diffs."""

    def run(self, variants: list[Any]) -> dict[str, Any]:
        if not variants:
            return {
                "best_value": None,
                "luxury": None,
                "budget": None,
                "feature_differences": [],
            }
        by_price = sorted(variants, key=lambda v: float(v.price))
        budget = by_price[0]
        luxury = by_price[-1]
        # Best value = prefer an explicit 'value' tier, else the median variant.
        value = next(
            (v for v in variants if v.tier == "value"), by_price[len(by_price) // 2]
        )
        return {
            "best_value": {
                "variant_id": str(value.id),
                "name": value.name,
                "why": "Best feature-per-rupee balance",
            },
            "luxury": {"variant_id": str(luxury.id), "name": luxury.name},
            "budget": {"variant_id": str(budget.id), "name": budget.name},
            "feature_differences": [
                {
                    "name": v.name,
                    "tier": v.tier,
                    "price": float(v.price),
                    "feature_diff": v.feature_diff or {},
                }
                for v in by_price
            ],
        }
