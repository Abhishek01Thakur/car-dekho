"""API contract test — asserts the OpenAPI surface matches docs/api-documentation.md.

Runs without any external services.
"""

from __future__ import annotations

from app.main import app

EXPECTED = {
    ("post", "/auth/register"),
    ("post", "/auth/login"),
    ("post", "/auth/refresh"),
    ("post", "/auth/logout"),
    ("get", "/users/me"),
    ("put", "/users/me"),
    ("get", "/cars"),
    ("get", "/cars/{car_id}"),
    ("get", "/cars/search"),
    ("post", "/recommend"),
    ("post", "/compare"),
    ("post", "/chat"),
    ("post", "/persona"),
    ("post", "/ownership"),
    ("post", "/reviews/summarize"),
    ("post", "/variant"),
    ("get", "/report"),
}


def test_all_documented_endpoints_present():
    schema = app.openapi()
    actual = {(method, path) for path, ops in schema["paths"].items() for method in ops}
    missing = EXPECTED - actual
    assert not missing, f"Missing documented endpoints: {sorted(missing)}"


def test_recommendation_response_shape_documented():
    schema = app.openapi()
    comps = schema["components"]["schemas"]
    assert "RecommendationItem" in comps
    props = comps["RecommendationItem"]["properties"]
    for field in (
        "car_id",
        "match_score",
        "reasons",
        "pros",
        "cons",
        "suitable_for",
        "unsuitable_for",
        "expected_ownership_cost",
        "alternatives",
    ):
        assert field in props, f"RecommendationItem missing '{field}'"
