"""Buyer Understanding and Conversation Memory agents."""

from __future__ import annotations

import json
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.agents.base import AgentContext
from app.ai.prompts import CONVERSATION_PROMPT, SYSTEM_PROMPT
from app.db.models import ConversationHistory

# Cheap deterministic intent labels used when no LLM key is configured.
_INTENT_KEYWORDS = {
    "compare": "compare",
    "vs": "compare",
    "review": "summarize_reviews",
    "cost": "ownership_cost",
    "variant": "variant_advice",
    "recommend": "recommend",
    "suggest": "recommend",
}


class BuyerUnderstandingAgent:
    """Interview the user and extract requirement slots into the persona."""

    async def run(self, ctx: AgentContext, message: str) -> dict[str, Any]:
        if ctx.llm_available:
            user = CONVERSATION_PROMPT.format(
                conversation_so_far=_format_history(ctx.history) or "(no prior turns)",
                known_requirements=json.dumps(ctx.persona),
                user_message=message,
            )
            data = await ctx.provider.complete_json(SYSTEM_PROMPT, user)
            extracted = data.get("extracted") or {}
            ctx.persona.update({k: v for k, v in extracted.items() if v is not None})
            ctx.intent = data.get("intent") or _fallback_intent(message)
            reply = data.get("reply") or "Could you tell me more about your needs?"
            return {"reply": reply, "intent": ctx.intent, "persona_updates": extracted}

        # Fallback: deterministic intent, echo-style reply.
        ctx.intent = _fallback_intent(message)
        return {
            "reply": "Noted. What's your budget and which city are you buying in?",
            "intent": ctx.intent,
            "persona_updates": {},
        }


def _format_history(history: list[dict[str, Any]], limit: int = 10) -> str:
    """Render recent turns as a compact transcript for the conversation prompt."""
    lines = []
    for turn in history[-limit:]:
        msg = (turn.get("message") or "").strip()
        if msg:
            lines.append(f"{turn.get('role', 'user')}: {msg}")
    return "\n".join(lines)


def _fallback_intent(message: str) -> str:
    lowered = message.lower()
    for kw, intent in _INTENT_KEYWORDS.items():
        if kw in lowered:
            return intent
    return "collect_requirements"


class ConversationMemoryAgent:
    """Load and persist conversation context for continuity."""

    async def load(
        self, db: AsyncSession, session_id: uuid.UUID, limit: int = 20
    ) -> list[dict[str, Any]]:
        rows = await db.scalars(
            select(ConversationHistory)
            .where(ConversationHistory.session_id == session_id)
            .order_by(ConversationHistory.created_at.desc())
            .limit(limit)
        )
        return [
            {"role": r.role, "message": r.message, "intent": r.intent}
            for r in reversed(list(rows))
        ]

    async def store(
        self,
        db: AsyncSession,
        session_id: uuid.UUID,
        user_id: uuid.UUID | None,
        role: str,
        message: str,
        intent: str | None = None,
    ) -> None:
        db.add(
            ConversationHistory(
                session_id=session_id,
                user_id=user_id,
                role=role,
                message=message,
                intent=intent,
            )
        )
        await db.commit()
