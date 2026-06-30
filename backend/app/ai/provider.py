"""LLM provider abstraction.

Selected by ``LLM_PROVIDER`` (openai | gemini). OpenAI (GPT-5.5) is the default
and the provider wired/tested first; Gemini 2.5 Pro is supported behind the same
interface. Heavy SDKs are imported lazily inside methods so the rest of the app
(and the scoring engine) can be imported and unit-tested without them installed.
"""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from functools import lru_cache
from typing import Any

from app.config import settings


class LLMProvider(ABC):
    """Minimal interface the AI pipeline depends on."""

    name: str

    @abstractmethod
    async def complete(
        self, system: str, user: str, *, temperature: float = 0.2
    ) -> str:
        """Return the model's text completion."""

    async def complete_json(
        self, system: str, user: str, *, temperature: float = 0.0
    ) -> dict[str, Any]:
        """Return parsed JSON from the model. Falls back to ``{}`` on parse error.

        The system prompt should instruct the model to emit JSON only. We strip
        common markdown fences before parsing.
        """
        raw = await self.complete(system, user, temperature=temperature)
        return _parse_json(raw)


def _parse_json(raw: str) -> dict[str, Any]:
    text = raw.strip()
    if text.startswith("```"):
        text = text.split("```", 2)[1] if "```" in text[3:] else text[3:]
        text = text.removeprefix("json").strip().strip("`").strip()
    try:
        return json.loads(text)
    except (json.JSONDecodeError, ValueError):
        start, end = text.find("{"), text.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(text[start : end + 1])
            except json.JSONDecodeError:
                return {}
        return {}


class OpenAIProvider(LLMProvider):
    name = "openai"

    def __init__(self) -> None:
        self._client = None

    def _get_client(self):
        if self._client is None:
            from openai import AsyncOpenAI

            self._client = AsyncOpenAI(
                api_key=settings.openai_api_key,
                base_url=settings.openai_base_url or None,
            )
        return self._client

    async def complete(
        self, system: str, user: str, *, temperature: float = 0.2
    ) -> str:
        client = self._get_client()
        resp = await client.chat.completions.create(
            model=settings.openai_model,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        return resp.choices[0].message.content or ""


class GeminiProvider(LLMProvider):
    name = "gemini"

    def __init__(self) -> None:
        self._model = None

    def _get_model(self):
        if self._model is None:
            import google.generativeai as genai

            genai.configure(api_key=settings.gemini_api_key)
            self._model = genai.GenerativeModel(settings.gemini_model)
        return self._model

    async def complete(
        self, system: str, user: str, *, temperature: float = 0.2
    ) -> str:
        model = self._get_model()
        resp = await model.generate_content_async(
            f"{system}\n\n{user}",
            generation_config={"temperature": temperature},
        )
        return resp.text or ""


@lru_cache
def get_provider() -> LLMProvider:
    if settings.llm_provider == "gemini":
        return GeminiProvider()
    return OpenAIProvider()
