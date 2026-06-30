"""Seed a small, realistic car catalog with variants, reviews, and ownership costs.

Run:  python scripts/seed.py   (or: docker compose exec backend python scripts/seed.py)

The script self-bootstraps sys.path, so no PYTHONPATH is required either way.

The catalog is intentionally diverse — multiple fuels, body types, safety
ratings, seat counts, and city-availability sets — so the business rules in the
recommendation engine (budget ceiling, city exclusion, safety weighting, EV
charging gate, fuel-by-running, size-by-family) can all be exercised.

Phase 4 extends this script to push embeddings into Qdrant.
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

# Allow running as a bare script (``python scripts/seed.py``) without setting
# PYTHONPATH: ensure the backend root (parent of scripts/) is importable.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import settings
from app.db.base import SessionLocal
from app.db.models import Car, CarVariant, OwnershipCost, Review
from sqlalchemy import select
from sqlalchemy.orm import selectinload

ALL_METROS = ["Mumbai", "Delhi", "Bangalore", "Pune", "Hyderabad", "Chennai"]

# (car_kwargs, variants, reviews, ownership)
CATALOG = [
    {
        "car": dict(
            brand="Maruti Suzuki",
            model="Swift",
            body_type="Hatchback",
            fuel="petrol",
            transmission="Manual",
            safety_rating=4,
            base_price=650000,
            mileage=22.5,
            seats=5,
            resale_value=65.0,
            features={"airbags": 6, "infotainment": True, "sunroof": False},
            dimensions={"length_mm": 3860, "boot_l": 268},
            available_cities=ALL_METROS,
        ),
        "variants": [
            ("LXi", 650000, "budget", {"alloy_wheels": False}),
            ("VXi", 750000, "value", {"alloy_wheels": True, "touchscreen": True}),
            ("ZXi+", 890000, "luxury", {"alloy_wheels": True, "auto_ac": True}),
        ],
        "reviews": [
            (5, "Fantastic mileage and easy to drive in the city.", "owner"),
            (4, "Peppy engine, but rear seat space is tight.", "expert"),
            (3, "Road noise creeps in at highway speeds.", "owner"),
        ],
        "ownership": dict(
            fuel_cost=300000,
            insurance=80000,
            maintenance=60000,
            service=40000,
            depreciation=230000,
            five_year_total=710000,
            annual_running_km=12000,
        ),
    },
    {
        "car": dict(
            brand="Tata",
            model="Punch",
            body_type="SUV",
            fuel="petrol",
            transmission="Manual",
            safety_rating=5,
            base_price=700000,
            mileage=20.0,
            seats=5,
            resale_value=60.0,
            features={"airbags": 2, "ground_clearance_mm": 187, "infotainment": True},
            dimensions={"length_mm": 3827, "boot_l": 366},
            available_cities=ALL_METROS,
        ),
        "variants": [
            ("Pure", 700000, "budget", {"touchscreen": False}),
            ("Adventure", 820000, "value", {"touchscreen": True, "rear_camera": True}),
            ("Creative", 980000, "luxury", {"sunroof": True, "auto_ac": True}),
        ],
        "reviews": [
            (5, "5-star safety at this price is unbeatable.", "expert"),
            (4, "Great build quality and high seating.", "owner"),
        ],
        "ownership": dict(
            fuel_cost=330000,
            insurance=85000,
            maintenance=65000,
            service=42000,
            depreciation=260000,
            five_year_total=782000,
            annual_running_km=12000,
        ),
    },
    {
        "car": dict(
            brand="Hyundai",
            model="Creta",
            body_type="SUV",
            fuel="petrol",
            transmission="Automatic",
            safety_rating=5,
            base_price=1100000,
            mileage=17.0,
            seats=5,
            resale_value=62.0,
            features={"airbags": 6, "sunroof": True, "adas": True},
            dimensions={"length_mm": 4300, "boot_l": 433},
            available_cities=ALL_METROS,
        ),
        "variants": [
            ("E", 1100000, "budget", {"sunroof": False}),
            ("SX", 1500000, "value", {"sunroof": True, "ventilated_seats": True}),
            ("SX(O)", 1900000, "luxury", {"adas": True, "bose_audio": True}),
        ],
        "reviews": [
            (5, "Loaded with features and very comfortable.", "owner"),
            (4, "Infotainment occasionally lags.", "owner"),
            (4, "Refined engine, good for long highway drives.", "expert"),
        ],
        "ownership": dict(
            fuel_cost=420000,
            insurance=130000,
            maintenance=90000,
            service=70000,
            depreciation=520000,
            five_year_total=1230000,
            annual_running_km=15000,
        ),
    },
    {
        "car": dict(
            brand="Tata",
            model="Nexon EV",
            body_type="SUV",
            fuel="electric",
            transmission="Automatic",
            safety_rating=5,
            base_price=1500000,
            mileage=0.0,
            seats=5,
            resale_value=50.0,
            features={"airbags": 6, "range_km": 465, "fast_charging": True},
            dimensions={"length_mm": 3994, "boot_l": 350},
            available_cities=["Mumbai", "Bangalore", "Pune"],  # limited availability
        ),
        "variants": [
            ("Creative", 1500000, "value", {"fast_charge": True}),
            ("Empowered+", 1700000, "luxury", {"sunroof": True, "jbl_audio": True}),
        ],
        "reviews": [
            (5, "Silent, quick, and cheap to run if you can charge at home.", "owner"),
            (3, "Public charging is hard to find on highways.", "owner"),
        ],
        "ownership": dict(
            fuel_cost=90000,
            insurance=140000,
            maintenance=50000,
            service=30000,
            depreciation=620000,
            five_year_total=930000,
            annual_running_km=15000,
        ),
    },
    {
        "car": dict(
            brand="Toyota",
            model="Innova Crysta",
            body_type="MPV",
            fuel="diesel",
            transmission="Automatic",
            safety_rating=4,
            base_price=2000000,
            mileage=14.0,
            seats=7,
            resale_value=70.0,
            features={"airbags": 7, "captain_seats": True},
            dimensions={"length_mm": 4735, "boot_l": 300},
            available_cities=ALL_METROS,
        ),
        "variants": [
            ("GX", 2000000, "budget", {"captain_seats": False}),
            ("VX", 2400000, "value", {"captain_seats": True}),
            ("ZX", 2700000, "luxury", {"ventilated_seats": True, "jbl_audio": True}),
        ],
        "reviews": [
            (5, "Bulletproof reliability and great for large families.", "owner"),
            (4, "Thirsty in city traffic but superb on highways.", "expert"),
        ],
        "ownership": dict(
            fuel_cost=520000,
            insurance=180000,
            maintenance=120000,
            service=90000,
            depreciation=600000,
            five_year_total=1510000,
            annual_running_km=20000,
        ),
    },
    {
        "car": dict(
            brand="Mahindra",
            model="Thar",
            body_type="SUV",
            fuel="diesel",
            transmission="Manual",
            safety_rating=4,
            base_price=1400000,
            mileage=15.2,
            seats=4,
            resale_value=75.0,
            features={"airbags": 2, "four_wheel_drive": True},
            dimensions={"length_mm": 3985, "boot_l": 0},
            available_cities=["Delhi", "Pune", "Hyderabad"],  # limited availability
        ),
        "variants": [
            ("AX", 1400000, "budget", {"four_wheel_drive": False}),
            ("LX", 1650000, "luxury", {"four_wheel_drive": True, "touchscreen": True}),
        ],
        "reviews": [
            (5, "Unstoppable off-road and looks fantastic.", "owner"),
            (3, "Impractical as a daily city car; tiny boot.", "expert"),
        ],
        "ownership": dict(
            fuel_cost=480000,
            insurance=120000,
            maintenance=100000,
            service=70000,
            depreciation=350000,
            five_year_total=1120000,
            annual_running_km=18000,
        ),
    },
]


async def seed() -> None:
    async with SessionLocal() as session:
        existing = await session.scalar(select(Car).limit(1))
        if existing is not None:
            print("Catalog already seeded — skipping.")
            return

        for entry in CATALOG:
            car = Car(**entry["car"])
            session.add(car)
            await session.flush()  # assign car.id

            for name, price, tier, diff in entry["variants"]:
                session.add(
                    CarVariant(
                        car_id=car.id,
                        name=name,
                        price=price,
                        tier=tier,
                        feature_diff=diff,
                    )
                )
            for rating, body, source in entry["reviews"]:
                session.add(
                    Review(car_id=car.id, rating=rating, body=body, source=source)
                )
            session.add(OwnershipCost(car_id=car.id, **entry["ownership"]))

        await session.commit()
        print(
            f"Seeded {len(CATALOG)} cars with variants, reviews, and ownership costs."
        )


def _car_text(car: Car) -> str:
    feats = ", ".join((car.features or {}).keys())
    return (
        f"{car.brand} {car.model}, a {car.fuel} {car.body_type} with "
        f"{car.seats} seats, {car.safety_rating}-star safety, mileage {car.mileage}, "
        f"priced from {car.base_price}. Features: {feats}."
    )


async def seed_embeddings() -> None:
    """Embed cars + reviews into Qdrant. Skips gracefully without an API key."""
    if not settings.openai_api_key:
        print("OPENAI_API_KEY not set — skipping embedding step.")
        return

    from app.ai.embeddings import embed_texts
    from app.ai.qdrant_client import (
        CARS_COLLECTION,
        REVIEWS_COLLECTION,
        ensure_collections,
        upsert,
    )

    await ensure_collections()
    async with SessionLocal() as session:
        cars = list(
            await session.scalars(select(Car).options(selectinload(Car.reviews)))
        )
        if not cars:
            print("No cars to embed.")
            return

        car_vecs = await embed_texts([_car_text(c) for c in cars])
        for car, vec in zip(cars, car_vecs, strict=True):
            await upsert(
                CARS_COLLECTION,
                str(car.id),
                vec,
                {"car_id": str(car.id), "brand": car.brand, "model": car.model},
            )
            if car.reviews:
                rvecs = await embed_texts([r.body for r in car.reviews])
                for review, rvec in zip(car.reviews, rvecs, strict=True):
                    await upsert(
                        REVIEWS_COLLECTION,
                        str(review.id),
                        rvec,
                        {
                            "car_id": str(car.id),
                            "rating": review.rating,
                            "body": review.body,
                        },
                    )
    print("Embedded cars and reviews into Qdrant.")


async def main() -> None:
    await seed()
    await seed_embeddings()


if __name__ == "__main__":
    asyncio.run(main())
