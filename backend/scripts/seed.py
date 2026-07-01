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
    {
        "car": dict(
            brand="Maruti Suzuki",
            model="Baleno",
            body_type="Hatchback",
            fuel="petrol",
            transmission="Manual",
            safety_rating=4,
            base_price=700000,
            mileage=22.9,
            seats=5,
            resale_value=63.0,
            features={"airbags": 6, "infotainment": True, "heads_up_display": True},
            dimensions={"length_mm": 3990, "boot_l": 318},
            available_cities=ALL_METROS,
        ),
        "variants": [
            ("Sigma", 700000, "budget", {"touchscreen": False}),
            ("Delta", 800000, "value", {"touchscreen": True, "alloy_wheels": True}),
            ("Alpha", 950000, "luxury", {"heads_up_display": True, "surround_camera": True}),
        ],
        "reviews": [
            (5, "Spacious cabin and excellent fuel economy.", "owner"),
            (4, "Feature-rich for the price; light steering is city-friendly.", "expert"),
        ],
        "ownership": dict(
            fuel_cost=300000,
            insurance=82000,
            maintenance=58000,
            service=40000,
            depreciation=250000,
            five_year_total=730000,
            annual_running_km=12000,
        ),
    },
    {
        "car": dict(
            brand="Tata",
            model="Nexon",
            body_type="SUV",
            fuel="petrol",
            transmission="Automatic",
            safety_rating=5,
            base_price=800000,
            mileage=17.4,
            seats=5,
            resale_value=61.0,
            features={"airbags": 6, "sunroof": True, "infotainment": True},
            dimensions={"length_mm": 3993, "boot_l": 382},
            available_cities=ALL_METROS,
        ),
        "variants": [
            ("Smart", 800000, "budget", {"sunroof": False}),
            ("Creative", 1100000, "value", {"sunroof": True, "rear_camera": True}),
            ("Fearless+", 1400000, "luxury", {"ventilated_seats": True, "jbl_audio": True}),
        ],
        "reviews": [
            (5, "5-star GNCAP safety and a solid build.", "expert"),
            (4, "Punchy turbo-petrol, but AMT can feel jerky.", "owner"),
            (4, "Great value SUV for young families.", "owner"),
        ],
        "ownership": dict(
            fuel_cost=350000,
            insurance=95000,
            maintenance=70000,
            service=48000,
            depreciation=300000,
            five_year_total=863000,
            annual_running_km=13000,
        ),
    },
    {
        "car": dict(
            brand="Honda",
            model="City",
            body_type="Sedan",
            fuel="petrol",
            transmission="Automatic",
            safety_rating=5,
            base_price=1200000,
            mileage=18.4,
            seats=5,
            resale_value=64.0,
            features={"airbags": 6, "sunroof": True, "adas": True, "infotainment": True},
            dimensions={"length_mm": 4553, "boot_l": 506},
            available_cities=ALL_METROS,
        ),
        "variants": [
            ("SV", 1200000, "budget", {"sunroof": False, "adas": False}),
            ("VX", 1500000, "value", {"sunroof": True}),
            ("ZX", 1700000, "luxury", {"adas": True, "ventilated_seats": True}),
        ],
        "reviews": [
            (5, "Refined, comfortable, and a large boot for road trips.", "expert"),
            (4, "Sensing ADAS works well; premium feel throughout.", "owner"),
        ],
        "ownership": dict(
            fuel_cost=420000,
            insurance=125000,
            maintenance=85000,
            service=65000,
            depreciation=470000,
            five_year_total=1165000,
            annual_running_km=14000,
        ),
    },
    {
        "car": dict(
            brand="Kia",
            model="Seltos",
            body_type="SUV",
            fuel="diesel",
            transmission="Automatic",
            safety_rating=5,
            base_price=1300000,
            mileage=20.7,
            seats=5,
            resale_value=60.0,
            features={"airbags": 6, "sunroof": True, "adas": True, "ventilated_seats": True},
            dimensions={"length_mm": 4365, "boot_l": 433},
            available_cities=ALL_METROS,
        ),
        "variants": [
            ("HTE", 1300000, "budget", {"sunroof": False}),
            ("HTX", 1750000, "value", {"sunroof": True, "ventilated_seats": True}),
            ("X-Line", 2050000, "luxury", {"adas": True, "bose_audio": True}),
        ],
        "reviews": [
            (5, "Torquey diesel returns great highway mileage.", "owner"),
            (4, "Loaded with tech; ride is slightly firm.", "expert"),
        ],
        "ownership": dict(
            fuel_cost=360000,
            insurance=140000,
            maintenance=95000,
            service=72000,
            depreciation=560000,
            five_year_total=1227000,
            annual_running_km=18000,
        ),
    },
    {
        "car": dict(
            brand="Maruti Suzuki",
            model="Grand Vitara",
            body_type="SUV",
            fuel="hybrid",
            transmission="Automatic",
            safety_rating=4,
            base_price=1400000,
            mileage=27.9,
            seats=5,
            resale_value=62.0,
            features={"airbags": 6, "sunroof": True, "strong_hybrid": True, "awd": False},
            dimensions={"length_mm": 4345, "boot_l": 373},
            available_cities=ALL_METROS,
        ),
        "variants": [
            ("Sigma", 1400000, "budget", {"sunroof": False, "strong_hybrid": False}),
            ("Zeta", 1750000, "value", {"sunroof": True}),
            ("Alpha", 2000000, "luxury", {"strong_hybrid": True, "ventilated_seats": True}),
        ],
        "reviews": [
            (5, "Hybrid sips fuel — 27+ km/l in the city is real.", "owner"),
            (4, "Smooth and quiet, though boot shrinks on the hybrid.", "expert"),
        ],
        "ownership": dict(
            fuel_cost=240000,
            insurance=130000,
            maintenance=80000,
            service=60000,
            depreciation=490000,
            five_year_total=1000000,
            annual_running_km=15000,
        ),
    },
    {
        "car": dict(
            brand="Mahindra",
            model="XUV700",
            body_type="SUV",
            fuel="diesel",
            transmission="Automatic",
            safety_rating=5,
            base_price=1600000,
            mileage=16.0,
            seats=7,
            resale_value=63.0,
            features={"airbags": 7, "adas": True, "panoramic_sunroof": True, "third_row": True},
            dimensions={"length_mm": 4695, "boot_l": 240},
            available_cities=ALL_METROS,
        ),
        "variants": [
            ("MX", 1600000, "budget", {"adas": False, "third_row": False}),
            ("AX5", 2000000, "value", {"third_row": True}),
            ("AX7 L", 2600000, "luxury", {"adas": True, "panoramic_sunroof": True}),
        ],
        "reviews": [
            (5, "Segment-leading features and a genuine 7-seater.", "expert"),
            (5, "ADAS and space make it a superb family highway car.", "owner"),
            (3, "Waiting periods are long and software can glitch.", "owner"),
        ],
        "ownership": dict(
            fuel_cost=460000,
            insurance=160000,
            maintenance=110000,
            service=85000,
            depreciation=620000,
            five_year_total=1435000,
            annual_running_km=18000,
        ),
    },
    {
        "car": dict(
            brand="Kia",
            model="Carens",
            body_type="MPV",
            fuel="petrol",
            transmission="Manual",
            safety_rating=3,
            base_price=1100000,
            mileage=15.2,
            seats=7,
            resale_value=58.0,
            features={"airbags": 6, "third_row": True, "infotainment": True},
            dimensions={"length_mm": 4540, "boot_l": 216},
            available_cities=ALL_METROS,
        ),
        "variants": [
            ("Premium", 1100000, "budget", {"alloy_wheels": False}),
            ("Prestige", 1400000, "value", {"sunroof": True, "ventilated_seats": True}),
            ("Luxury Plus", 1700000, "luxury", {"bose_audio": True, "captain_seats": True}),
        ],
        "reviews": [
            (4, "Practical, flexible seating for growing families.", "owner"),
            (3, "3-star safety is a step behind newer rivals.", "expert"),
        ],
        "ownership": dict(
            fuel_cost=400000,
            insurance=120000,
            maintenance=80000,
            service=58000,
            depreciation=440000,
            five_year_total=1098000,
            annual_running_km=15000,
        ),
    },
    {
        "car": dict(
            brand="Tata",
            model="Tiago EV",
            body_type="Hatchback",
            fuel="electric",
            transmission="Automatic",
            safety_rating=4,
            base_price=850000,
            mileage=0.0,
            seats=5,
            resale_value=48.0,
            features={"airbags": 2, "range_km": 315, "fast_charging": True},
            dimensions={"length_mm": 3769, "boot_l": 240},
            available_cities=["Mumbai", "Delhi", "Bangalore", "Pune"],
        ),
        "variants": [
            ("XE MR", 850000, "budget", {"fast_charge": False}),
            ("XZ+ LR", 1150000, "value", {"fast_charge": True, "touchscreen": True}),
        ],
        "reviews": [
            (5, "Cheapest way into EV life; perfect second city car.", "owner"),
            (3, "Range drops with AC on; strictly a city runabout.", "owner"),
        ],
        "ownership": dict(
            fuel_cost=60000,
            insurance=95000,
            maintenance=35000,
            service=22000,
            depreciation=380000,
            five_year_total=592000,
            annual_running_km=12000,
        ),
    },
    {
        "car": dict(
            brand="Toyota",
            model="Fortuner",
            body_type="SUV",
            fuel="diesel",
            transmission="Automatic",
            safety_rating=5,
            base_price=3300000,
            mileage=12.0,
            seats=7,
            resale_value=78.0,
            features={"airbags": 7, "four_wheel_drive": True, "third_row": True},
            dimensions={"length_mm": 4795, "boot_l": 296},
            available_cities=ALL_METROS,
        ),
        "variants": [
            ("4x2 AT", 3300000, "budget", {"four_wheel_drive": False}),
            ("4x4 AT", 3900000, "value", {"four_wheel_drive": True}),
            ("Legender", 4500000, "luxury", {"ventilated_seats": True, "jbl_audio": True}),
        ],
        "reviews": [
            (5, "Unmatched road presence, reliability, and resale value.", "owner"),
            (4, "Thirsty and pricey, but it goes anywhere.", "expert"),
        ],
        "ownership": dict(
            fuel_cost=650000,
            insurance=260000,
            maintenance=160000,
            service=120000,
            depreciation=760000,
            five_year_total=1950000,
            annual_running_km=18000,
        ),
    },
]


async def seed() -> None:
    async with SessionLocal() as session:
        # Additive & idempotent: only insert cars not already present (matched by
        # brand + model), so re-running after adding to CATALOG picks up just the
        # new ones instead of skipping the whole catalog.
        existing = {
            tuple(row)
            for row in (await session.execute(select(Car.brand, Car.model))).all()
        }

        added = 0
        for entry in CATALOG:
            key = (entry["car"]["brand"], entry["car"]["model"])
            if key in existing:
                continue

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
            added += 1

        await session.commit()
        if added:
            print(
                f"Seeded {added} new car(s) with variants, reviews, and ownership "
                f"costs ({len(existing)} already present)."
            )
        else:
            print(f"Catalog already up to date — {len(existing)} cars, nothing to add.")


def _car_text(car: Car) -> str:
    feats = ", ".join((car.features or {}).keys())
    return (
        f"{car.brand} {car.model}, a {car.fuel} {car.body_type} with "
        f"{car.seats} seats, {car.safety_rating}-star safety, mileage {car.mileage}, "
        f"priced from {car.base_price}. Features: {feats}."
    )


async def seed_embeddings() -> None:
    """Embed cars + reviews into Qdrant. Skips gracefully without a usable key."""
    from app.ai.embeddings import _provider, embed_texts

    prov = _provider()
    embed_key = settings.embeddings_api_key or (
        settings.gemini_api_key if prov == "gemini" else settings.openai_api_key
    )
    if not embed_key:
        print(f"No embeddings credentials for provider '{prov}' — skipping embeddings.")
        return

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
