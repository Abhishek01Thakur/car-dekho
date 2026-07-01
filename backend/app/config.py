"""Application settings.

Values are read from environment variables (or a local ``.env`` file). See
``docs/deployment-guide.md`` §2 for the canonical variable list. In production,
secrets are sourced from Azure Key Vault and injected as environment variables —
never bake them into images or commit ``.env``.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- App ---
    app_name: str = "CarCompass AI"
    environment: Literal["local", "dev", "staging", "production"] = "local"
    debug: bool = True
    api_prefix: str = ""  # NGINX proxies under /api; FastAPI mounts at root.

    # --- Database ---
    database_url: str = (
        "postgresql+asyncpg://carcompass:carcompass@localhost:5432/carcompass"
    )

    # --- Cache / broker ---
    redis_url: str = "redis://localhost:6379/0"

    # --- Vector store ---
    qdrant_url: str = "http://localhost:6333"

    # --- Auth ---
    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # --- AI ---
    llm_provider: Literal["openai", "gemini"] = "openai"
    openai_api_key: str = ""
    # Custom OpenAI-compatible endpoint. Empty = real OpenAI. Set this to point at
    # a local/self-hosted server such as Ollama (http://host.docker.internal:11434/v1).
    openai_base_url: str = ""
    gemini_api_key: str = ""
    openai_model: str = "gpt-5.5"
    gemini_model: str = "gemini-2.5-pro"
    # Embeddings are provider-aware (see app/ai/embeddings.py): OpenAI uses
    # embedding_model; Gemini uses gemini_embedding_model.
    embedding_model: str = "text-embedding-3-large"
    gemini_embedding_model: str = "text-embedding-004"
    # Embedding vector size for Qdrant collections. 0 = auto (768 for Gemini,
    # 3072 for OpenAI text-embedding-3-large). Override for other models, e.g.
    # Ollama nomic-embed-text = 768. Changing it requires a re-seed.
    embedding_dim: int = 0
    # Embeddings may use a DIFFERENT provider/endpoint than chat — essential when
    # the chat provider offers no embeddings API (Groq, OpenRouter, Anthropic, …).
    # "" = follow llm_provider; else "openai" (incl. OpenAI-compatible like Ollama)
    # or "gemini". The *_base_url / *_api_key default to the OpenAI chat ones.
    embeddings_provider: str = ""
    embeddings_base_url: str = ""
    embeddings_api_key: str = ""
    # Max seconds to wait for an LLM explanation before falling back to the
    # deterministic one. 0 = no limit. Useful with slow local models (Ollama).
    llm_request_timeout: int = 0

    # --- Storage ---
    azure_blob_connection_string: str = ""

    # --- CORS ---
    cors_origins: list[str] = ["http://localhost:3000"]

    # --- Rate limiting ---
    rate_limit_per_minute: int = 120


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()


settings = get_settings()
