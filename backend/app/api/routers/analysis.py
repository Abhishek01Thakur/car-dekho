"""Comparison, ownership, review-summary, and variant endpoints (public)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.ai.agents import (
    AgentContext,
    ComparisonAgent,
    OwnershipCostAgent,
    ReviewAnalysisAgent,
    VariantAdvisorAgent,
)
from app.db.models import Car, ComparisonHistory, OwnershipCost, Review
from app.db.session import get_db
from app.schemas.ai import (
    CompareRequest,
    CompareResponse,
    OwnershipRequest,
    OwnershipResponse,
    ReviewsSummarizeRequest,
    ReviewsSummarizeResponse,
    VariantRequest,
    VariantResponse,
)

router = APIRouter(tags=["analysis"])


@router.post("/compare", response_model=CompareResponse)
async def compare(payload: CompareRequest, db: AsyncSession = Depends(get_db)):
    cars = list(
        await db.scalars(
            select(Car)
            .where(Car.id.in_(payload.car_ids))
            .options(selectinload(Car.ownership_costs))
        )
    )
    if len(cars) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide at least two valid car_ids to compare.",
        )
    ctx = AgentContext(db=db)
    result = await ComparisonAgent().run(ctx, cars, ctx.persona)
    db.add(
        ComparisonHistory(
            car_ids=[str(c) for c in payload.car_ids], verdict=result["verdict"]
        )
    )
    await db.commit()
    return CompareResponse(**result)


@router.post("/ownership", response_model=OwnershipResponse)
async def ownership(payload: OwnershipRequest, db: AsyncSession = Depends(get_db)):
    stmt = select(OwnershipCost).where(OwnershipCost.car_id == payload.car_id)
    if payload.variant_id is not None:
        stmt = stmt.where(OwnershipCost.variant_id == payload.variant_id)
    oc = await db.scalar(stmt)
    if oc is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No ownership cost data for this car/variant.",
        )
    agent = OwnershipCostAgent()
    breakdown = agent.compute(oc, payload.annual_running_km)
    breakdown["summary"] = await agent.explain(AgentContext(db=db), breakdown)
    return OwnershipResponse(**breakdown)


@router.post("/reviews/summarize", response_model=ReviewsSummarizeResponse)
async def summarize_reviews(
    payload: ReviewsSummarizeRequest, db: AsyncSession = Depends(get_db)
):
    reviews = list(
        await db.scalars(select(Review).where(Review.car_id == payload.car_id))
    )
    texts = [r.body for r in reviews]
    result = await ReviewAnalysisAgent().run(AgentContext(db=db), texts)
    return ReviewsSummarizeResponse(**result)


@router.post("/variant", response_model=VariantResponse)
async def variant(payload: VariantRequest, db: AsyncSession = Depends(get_db)):
    car = await db.scalar(
        select(Car).where(Car.id == payload.car_id).options(selectinload(Car.variants))
    )
    if car is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Car not found"
        )
    result = VariantAdvisorAgent().run(car.variants)
    return VariantResponse(**result)
