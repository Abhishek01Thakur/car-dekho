"""End-to-end API integration tests (require TEST_DATABASE_URL; else skipped).

Exercises the golden path and asserts the budget/city business rules hold at the
HTTP layer, not just in the scoring unit tests.
"""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.asyncio


async def _register_and_login(client, email="buyer@example.com"):
    await client.post(
        "/auth/register",
        json={"email": email, "password": "passw0rd123", "full_name": "Test Buyer"},
    )
    resp = await client.post(
        "/auth/login", json={"email": email, "password": "passw0rd123"}
    )
    tokens = resp.json()
    return {"Authorization": f"Bearer {tokens['access_token']}"}


async def _seed(client):
    from scripts.seed import seed

    await seed()


async def test_auth_flow(client):
    headers = await _register_and_login(client)
    me = await client.get("/users/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "buyer@example.com"

    updated = await client.put(
        "/users/me", headers=headers, json={"city": "Mumbai", "state": "MH"}
    )
    assert updated.json()["city"] == "Mumbai"

    # No auth → 401
    assert (await client.get("/users/me")).status_code == 401


async def test_recommend_honours_budget_and_city(client):
    await _seed(client)
    headers = await _register_and_login(client, email="rec@example.com")

    # Budget below the Innova/Thar/Nexon prices; only affordable cars qualify.
    persona = await client.post(
        "/persona",
        headers=headers,
        json={
            "preferences": {
                "budget_max": 800000,
                "city": "Mumbai",
                "safety_priority": True,
            }
        },
    )
    assert persona.status_code == 200
    profile_id = persona.json()["buyer_profile_id"]

    rec = await client.post(
        "/recommend", headers=headers, json={"buyer_profile_id": profile_id}
    )
    assert rec.status_code == 200
    items = rec.json()["recommendations"]
    assert 0 < len(items) <= 5

    # Pull details and assert every recommended car obeys the hard rules.
    for item in items:
        car = (await client.get(f"/cars/{item['car_id']}")).json()
        assert car["base_price"] <= 800000  # budget ceiling
        assert "Mumbai" in (car["available_cities"] or [])  # city availability


async def test_compare_ownership_reviews_variant(client):
    await _seed(client)
    headers = await _register_and_login(client, email="cmp@example.com")

    cars = (await client.get("/cars", params={"page_size": 5})).json()["items"]
    ids = [c["id"] for c in cars[:2]]

    cmp = await client.post("/compare", json={"car_ids": ids})
    assert cmp.status_code == 200 and cmp.json()["verdict"]

    own = await client.post("/ownership", json={"car_id": ids[0]})
    assert own.status_code == 200 and own.json()["five_year_total"] >= 0

    rev = await client.post("/reviews/summarize", json={"car_id": ids[0]})
    assert rev.status_code == 200 and "overall_sentiment" in rev.json()

    var = await client.post("/variant", json={"car_id": ids[0]})
    assert var.status_code == 200 and var.json()["budget"] is not None

    report = await client.get("/report", headers=headers, params={"format": "json"})
    assert report.status_code == 200 and "sections" in report.json()
