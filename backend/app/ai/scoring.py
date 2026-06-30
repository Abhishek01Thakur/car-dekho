"""Weighted-scoring recommendation engine + business-rule enforcement.

This is the most correctness-critical module in the backend. The LLM does NOT
invent the ranking (``docs/ai-agents-and-prompts.md`` §4) — it reasons over and
explains the candidates this engine scores.

Two layers:
1. ``apply_hard_filters`` — NON-NEGOTIABLE business rules that *eliminate* cars
   (``docs/business-requirements.md`` §10):
     • budget ceiling — never recommend above the stated budget,
     • city availability — exclude cars not available in the user's city,
     • EV charging gate — exclude EVs when the user cannot charge.
2. ``score_candidates`` — weighted soft scoring across 11 dimensions, including
   the biases that *shift ranking* but don't eliminate:
     • poor safety → lower rank,
     • reviews influence score,
     • annual running biases fuel type,
     • future family plans bias vehicle size.

Inputs are plain dicts (decoupled from the ORM) so the engine is trivially
unit-testable. ``build_candidate`` adapts ORM rows into that shape.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

# Base weights; persona emphasis (safety_priority / mileage_importance) rescales
# the safety and mileage weights at scoring time.
DEFAULT_WEIGHTS: dict[str, float] = {
    "budget": 0.15,
    "safety": 0.15,
    "mileage": 0.10,
    "ownership": 0.15,
    "resale": 0.08,
    "review": 0.12,
    "features": 0.10,
    "brand": 0.05,
    "fuel_fit": 0.05,
    "size_fit": 0.05,
}

HIGH_RUNNING_KM = 15000
LOW_RUNNING_KM = 8000


@dataclass
class Candidate:
    car_id: str
    brand: str
    fuel: str
    body_type: str
    base_price: float
    safety_rating: int
    mileage: float
    seats: int
    resale_value: float | None = None
    five_year_total: float | None = None
    review_sentiment: float | None = None  # 0..1
    available_cities: list[str] = field(default_factory=list)
    features: dict[str, Any] = field(default_factory=dict)


@dataclass
class ScoredCandidate:
    car_id: str
    match_score: int
    breakdown: dict[str, float]


# --------------------------------------------------------------------------- #
# Layer 1 — hard filters (elimination)                                         #
# --------------------------------------------------------------------------- #
def passes_hard_rules(persona: dict[str, Any], c: Candidate) -> bool:
    budget_max = persona.get("budget_max")
    if budget_max is not None and c.base_price > budget_max:
        return False  # Rule 1: budget is a hard ceiling.

    city = persona.get("city")
    if city and c.available_cities and city not in c.available_cities:
        return False  # Rule 2: exclude cars unavailable in the user's city.

    if c.fuel.lower() == "electric" and persona.get("charging_available") is False:
        return False  # EV charging gate.

    return True


def apply_hard_filters(
    persona: dict[str, Any], candidates: list[Candidate]
) -> list[Candidate]:
    return [c for c in candidates if passes_hard_rules(persona, c)]


# --------------------------------------------------------------------------- #
# Layer 2 — weighted soft scoring                                              #
# --------------------------------------------------------------------------- #
def _effective_weights(persona: dict[str, Any]) -> dict[str, float]:
    w = dict(DEFAULT_WEIGHTS)
    if persona.get("safety_priority"):
        w["safety"] *= 2.0
    if persona.get("mileage_importance"):
        w["mileage"] *= 1.8
    return w


def _recommended_fuels(persona: dict[str, Any]) -> set[str] | None:
    km = persona.get("annual_running_km")
    if km is None:
        return None
    if km >= HIGH_RUNNING_KM:
        return {"diesel", "electric"}  # high running favors low per-km cost
    if km <= LOW_RUNNING_KM:
        return {"petrol", "cng"}
    return None


def _fuel_fit(persona: dict[str, Any], c: Candidate) -> float:
    pref = persona.get("fuel")
    if pref:
        return 1.0 if c.fuel.lower() == pref.lower() else 0.3
    recommended = _recommended_fuels(persona)
    if recommended is None:
        return 0.7
    return 1.0 if c.fuel.lower() in recommended else 0.5


def _needed_seats(persona: dict[str, Any]) -> int:
    if persona.get("future_family_plans") or (persona.get("family_size") or 0) >= 5:
        return 7
    if (persona.get("family_size") or 0) >= 3:
        return 5
    return persona.get("min_seats", 4)


def _size_fit(persona: dict[str, Any], c: Candidate) -> float:
    needed = _needed_seats(persona)
    if c.seats >= needed:
        return 1.0
    return max(0.2, c.seats / needed)


def _feature_match(persona: dict[str, Any], c: Candidate) -> float:
    desired = persona.get("desired_features") or []
    if not desired:
        return 0.7
    have = {k for k, v in (c.features or {}).items() if v}
    matched = sum(1 for d in desired if d in have)
    return matched / len(desired)


def _normalize_inverse(value: float | None, lo: float, hi: float) -> float:
    """Lower is better (cost). Returns 1 for the cheapest, 0 for the dearest."""
    if value is None or hi <= lo:
        return 0.5
    return max(0.0, min(1.0, (hi - value) / (hi - lo)))


def _normalize(value: float | None, lo: float, hi: float) -> float:
    if value is None or hi <= lo:
        return 0.5
    return max(0.0, min(1.0, (value - lo) / (hi - lo)))


def score_candidates(
    persona: dict[str, Any], candidates: list[Candidate]
) -> list[ScoredCandidate]:
    """Filter by hard rules, then weighted-score and rank the survivors."""
    survivors = apply_hard_filters(persona, candidates)
    if not survivors:
        return []

    weights = _effective_weights(persona)
    total_weight = sum(weights.values())
    budget_max = persona.get("budget_max")

    mileages = [c.mileage for c in survivors if c.mileage]
    m_lo, m_hi = (min(mileages), max(mileages)) if mileages else (0.0, 1.0)
    costs = [c.five_year_total for c in survivors if c.five_year_total]
    c_lo, c_hi = (min(costs), max(costs)) if costs else (0.0, 1.0)

    scored: list[ScoredCandidate] = []
    for c in survivors:
        # Affordability: cheaper relative to budget scores higher.
        if budget_max:
            budget = max(0.0, min(1.0, 1.0 - (c.base_price / budget_max)))
        else:
            budget = 0.5

        # EVs have no ICE mileage; treat their running efficiency as strong.
        mileage = (
            0.9 if c.fuel.lower() == "electric" else _normalize(c.mileage, m_lo, m_hi)
        )

        sub = {
            "budget": budget,
            "safety": c.safety_rating / 5.0,
            "mileage": mileage,
            "ownership": _normalize_inverse(c.five_year_total, c_lo, c_hi),
            "resale": (c.resale_value or 50.0) / 100.0,
            "review": c.review_sentiment if c.review_sentiment is not None else 0.6,
            "features": _feature_match(persona, c),
            "brand": _brand_fit(persona, c),
            "fuel_fit": _fuel_fit(persona, c),
            "size_fit": _size_fit(persona, c),
        }
        weighted = sum(sub[k] * weights[k] for k in weights) / total_weight
        scored.append(
            ScoredCandidate(
                car_id=c.car_id,
                match_score=round(weighted * 100),
                breakdown={k: round(v, 3) for k, v in sub.items()},
            )
        )

    scored.sort(key=lambda s: s.match_score, reverse=True)
    return scored


def _brand_fit(persona: dict[str, Any], c: Candidate) -> float:
    preferred = persona.get("brand_preference")
    if not preferred:
        return 0.6
    if isinstance(preferred, str):
        preferred = [preferred]
    return 1.0 if c.brand.lower() in {b.lower() for b in preferred} else 0.4


def top_n(scored: list[ScoredCandidate], n: int = 5) -> list[ScoredCandidate]:
    return scored[: max(3, min(n, 5))]


# --------------------------------------------------------------------------- #
# ORM adapter                                                                  #
# --------------------------------------------------------------------------- #
def build_candidate(car: Any, review_sentiment: float | None = None) -> Candidate:
    """Adapt an ORM ``Car`` (with ownership_costs loaded) into a Candidate."""
    five_year = None
    if getattr(car, "ownership_costs", None):
        five_year = float(car.ownership_costs[0].five_year_total)
    return Candidate(
        car_id=str(car.id),
        brand=car.brand,
        fuel=car.fuel,
        body_type=car.body_type,
        base_price=float(car.base_price),
        safety_rating=int(car.safety_rating),
        mileage=float(car.mileage),
        seats=int(car.seats),
        resale_value=float(car.resale_value) if car.resale_value is not None else None,
        five_year_total=five_year,
        review_sentiment=review_sentiment,
        available_cities=list(car.available_cities or []),
        features=dict(car.features or {}),
    )
