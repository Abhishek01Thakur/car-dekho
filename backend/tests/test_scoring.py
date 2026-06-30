"""Business-rule tests for the scoring engine (docs/business-requirements.md §10).

These assert the non-negotiable rules are enforced in *code*, not prompts.
"""

from __future__ import annotations

from app.ai.scoring import (
    Candidate,
    apply_hard_filters,
    score_candidates,
    top_n,
)


def _car(**kw) -> Candidate:
    base = dict(
        car_id="c",
        brand="Tata",
        fuel="petrol",
        body_type="SUV",
        base_price=800000,
        safety_rating=5,
        mileage=20.0,
        seats=5,
        resale_value=60.0,
        five_year_total=800000,
        review_sentiment=0.8,
        available_cities=["Mumbai", "Delhi"],
        features={},
    )
    base.update(kw)
    return Candidate(**base)


def test_budget_is_a_hard_ceiling():
    persona = {"budget_max": 1000000}
    cheap = _car(car_id="cheap", base_price=900000)
    pricey = _car(car_id="pricey", base_price=1200000)
    survivors = apply_hard_filters(persona, [cheap, pricey])
    ids = {c.car_id for c in survivors}
    assert "cheap" in ids
    assert "pricey" not in ids  # never recommend above budget


def test_city_unavailable_excluded():
    persona = {"city": "Chennai"}
    available = _car(car_id="ok", available_cities=["Chennai", "Mumbai"])
    elsewhere = _car(car_id="no", available_cities=["Mumbai", "Delhi"])
    ids = {c.car_id for c in apply_hard_filters(persona, [available, elsewhere])}
    assert ids == {"ok"}


def test_ev_gated_by_charging():
    ev = _car(car_id="ev", fuel="electric")
    petrol = _car(car_id="petrol", fuel="petrol")

    no_charge = apply_hard_filters({"charging_available": False}, [ev, petrol])
    assert {c.car_id for c in no_charge} == {"petrol"}  # EV excluded

    can_charge = apply_hard_filters({"charging_available": True}, [ev, petrol])
    assert {c.car_id for c in can_charge} == {"ev", "petrol"}  # EV allowed


def test_poor_safety_ranks_lower():
    persona = {"budget_max": 2000000, "safety_priority": True}
    safe = _car(car_id="safe", safety_rating=5)
    unsafe = _car(car_id="unsafe", safety_rating=2)
    ranked = score_candidates(persona, [unsafe, safe])
    assert ranked[0].car_id == "safe"
    assert ranked[0].match_score > ranked[1].match_score


def test_reviews_influence_score():
    persona = {"budget_max": 2000000}
    loved = _car(car_id="loved", review_sentiment=0.95)
    panned = _car(car_id="panned", review_sentiment=0.2)
    ranked = score_candidates(persona, [panned, loved])
    assert ranked[0].car_id == "loved"


def test_over_budget_never_in_results():
    persona = {"budget_max": 700000}
    ok = _car(car_id="ok", base_price=650000)
    over = _car(car_id="over", base_price=2500000)
    ranked = score_candidates(persona, [ok, over])
    assert all(s.car_id != "over" for s in ranked)


def test_top_n_clamped_between_3_and_5():
    persona = {"budget_max": 5000000}
    cars = [_car(car_id=f"c{i}", base_price=500000 + i * 1000) for i in range(10)]
    ranked = score_candidates(persona, cars)
    assert len(top_n(ranked, 5)) == 5
    assert len(top_n(ranked, 99)) == 5  # capped at 5
    assert len(top_n(ranked, 1)) == 3  # floored at 3


def test_high_running_biases_diesel_ev():
    persona = {"budget_max": 2000000, "annual_running_km": 20000}
    diesel = _car(car_id="diesel", fuel="diesel")
    petrol = _car(car_id="petrol", fuel="petrol")
    ranked = {s.car_id: s for s in score_candidates(persona, [diesel, petrol])}
    assert (
        ranked["diesel"].breakdown["fuel_fit"] > ranked["petrol"].breakdown["fuel_fit"]
    )
