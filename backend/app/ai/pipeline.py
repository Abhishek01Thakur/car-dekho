"""The fixed AI pipeline (docs/architecture.md §2).

A FIXED sequence, not ad-hoc LLM calls:

    1. Intent Detection      (Buyer Understanding Agent)
    2. Conversation Memory   (load prior context)
    3. Buyer Persona         (derive/refresh persona)
    4. Structured Search     (Postgres hard filters — budget/city/fuel)
    5. Vector Search         (Qdrant semantic, within the candidate set)
    6. Retrieve Reviews      (RAG grounding)
    7. LLM Reasoning         (over the SCORED candidates)
    8. Recommendation + Explanation
    9. Store Conversation

Structured filters (step 4) run BEFORE vector search (step 5) and BEFORE the LLM
(step 7) — that is how business rules become non-negotiable. Scoring happens in
``app.ai.scoring`` and is authoritative; the LLM only explains.
"""

from __future__ import annotations

import uuid
from typing import Any

from app.ai.agents import (
    AgentContext,
    BuyerUnderstandingAgent,
    ConversationMemoryAgent,
    ExplanationAgent,
    RecommendationAgent,
)


async def run_chat_turn(
    ctx: AgentContext, session_id: uuid.UUID, message: str
) -> dict[str, Any]:
    """Steps 1–3 + 9 for a conversational turn (no recommendation yet)."""
    memory = ConversationMemoryAgent()
    ctx.history = await memory.load(ctx.db, session_id)

    user_id = uuid.UUID(ctx.user_id) if ctx.user_id else None
    await memory.store(ctx.db, session_id, user_id, "user", message)

    result = await BuyerUnderstandingAgent().run(ctx, message)  # intent + persona

    await memory.store(
        ctx.db, session_id, user_id, "assistant", result["reply"], result["intent"]
    )
    return {
        "reply": result["reply"],
        "intent": result["intent"],
        "persona_updates": result["persona_updates"],
        "session_id": str(session_id),
    }


async def run_recommendation(ctx: AgentContext, limit: int = 5) -> list[dict[str, Any]]:
    """Steps 4–8: structured search → score → explain.

    Vector search / review retrieval enrich the candidate set when Qdrant and an
    embedding key are available; the structured candidate set is always the
    authoritative universe, so rules can never be bypassed.
    """
    rec_agent = RecommendationAgent()
    scored, cars = await rec_agent.run(ctx, limit=limit)  # steps 4 + 7 (scoring)

    explanation = ExplanationAgent()
    return await explanation.run(ctx, scored, cars)  # step 8
