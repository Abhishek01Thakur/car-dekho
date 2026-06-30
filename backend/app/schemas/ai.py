"""Schemas for the conversation / persona / recommendation / analysis endpoints."""

from __future__ import annotations

import uuid
from typing import Any

from pydantic import BaseModel, Field


# --- Conversation ---------------------------------------------------------- #
class ChatRequest(BaseModel):
    session_id: uuid.UUID | None = None
    message: str


class ChatResponse(BaseModel):
    reply: str
    intent: str
    persona_updates: dict[str, Any] = {}
    session_id: uuid.UUID


# --- Persona --------------------------------------------------------------- #
class PersonaRequest(BaseModel):
    session_id: uuid.UUID | None = None
    preferences: dict[str, Any] = Field(default_factory=dict)


class PersonaResponse(BaseModel):
    buyer_profile_id: uuid.UUID
    traits: list[str]
    derived_preferences: dict[str, Any]


# --- Recommendation -------------------------------------------------------- #
class RecommendRequest(BaseModel):
    session_id: uuid.UUID | None = None
    buyer_profile_id: uuid.UUID | None = None
    limit: int = 5


class OwnershipCostBrief(BaseModel):
    five_year_total: float
    currency: str = "INR"


class RecommendationItem(BaseModel):
    car_id: uuid.UUID
    match_score: int
    reasons: list[str] = []
    pros: list[str] = []
    cons: list[str] = []
    suitable_for: list[str] = []
    unsuitable_for: list[str] = []
    expected_ownership_cost: OwnershipCostBrief | None = None
    alternatives: list[uuid.UUID] = []


class RecommendResponse(BaseModel):
    recommendations: list[RecommendationItem]


# --- Comparison ------------------------------------------------------------ #
class CompareRequest(BaseModel):
    car_ids: list[uuid.UUID]
    session_id: uuid.UUID | None = None


class CompareResponse(BaseModel):
    dimensions: list[str]
    rows: list[dict[str, Any]]
    verdict: str


# --- Ownership ------------------------------------------------------------- #
class OwnershipRequest(BaseModel):
    car_id: uuid.UUID
    variant_id: uuid.UUID | None = None
    annual_running_km: int | None = None


class OwnershipResponse(BaseModel):
    fuel_cost: float
    insurance: float
    maintenance: float
    service: float
    depreciation: float
    five_year_total: float
    annual_running_km: int
    currency: str = "INR"
    summary: str | None = None


# --- Reviews --------------------------------------------------------------- #
class ReviewsSummarizeRequest(BaseModel):
    car_id: uuid.UUID


class ReviewsSummarizeResponse(BaseModel):
    positive: list[str]
    negative: list[str]
    common_complaints: list[str]
    overall_sentiment: str


# --- Variant --------------------------------------------------------------- #
class VariantRequest(BaseModel):
    car_id: uuid.UUID


class VariantResponse(BaseModel):
    best_value: dict[str, Any] | None
    luxury: dict[str, Any] | None
    budget: dict[str, Any] | None
    feature_differences: list[dict[str, Any]]
