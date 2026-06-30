"""Structured JSON logging and AI-call instrumentation.

Emits one JSON object per log line (request logs, API logs, AI logs, errors).
``log_ai_call`` records prompt/model/latency/tokens/retrieved-context for every
LLM interaction (docs/ai-agents-and-prompts.md §6).
"""

from __future__ import annotations

import json
import logging
import sys
from typing import Any


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        extra = getattr(record, "extra_fields", None)
        if extra:
            payload.update(extra)
        return json.dumps(payload, default=str)


def configure_logging(level: str = "INFO") -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(level)


def _log(name: str, message: str, **fields: Any) -> None:
    logging.getLogger(name).info(message, extra={"extra_fields": fields})


def log_request(method: str, path: str, status_code: int, latency_ms: float) -> None:
    _log(
        "carcompass.request",
        "request",
        method=method,
        path=path,
        status_code=status_code,
        latency_ms=round(latency_ms, 2),
    )


def log_ai_call(
    *,
    model: str,
    latency_ms: float,
    prompt_chars: int,
    tokens: int | None = None,
    retrieved_context: int | None = None,
) -> None:
    _log(
        "carcompass.ai",
        "ai_call",
        model=model,
        latency_ms=round(latency_ms, 2),
        prompt_chars=prompt_chars,
        tokens=tokens,
        retrieved_context=retrieved_context,
    )
