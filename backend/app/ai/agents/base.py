"""Shared agent context and helpers."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.provider import LLMProvider, get_provider


@dataclass
class AgentContext:
    """Carried through the LangGraph pipeline (docs/ai-agents-and-prompts.md §2)."""

    db: AsyncSession
    persona: dict[str, Any] = field(default_factory=dict)
    session_id: str | None = None
    user_id: str | None = None
    intent: str | None = None
    history: list[dict[str, Any]] = field(default_factory=list)
    provider: LLMProvider = field(default_factory=get_provider)

    @property
    def llm_available(self) -> bool:
        from app.config import settings

        if self.provider.name == "gemini":
            return bool(settings.gemini_api_key)
        return bool(settings.openai_api_key)
