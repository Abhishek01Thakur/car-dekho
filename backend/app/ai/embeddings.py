"""Embedding generation.

Provider-aware and independent of the chat provider (see settings.embeddings_*),
so a chat-only provider like Groq / OpenRouter / Anthropic can be paired with a
real embeddings backend (OpenAI, an OpenAI-compatible server like Ollama, or
Gemini). Embeddings are stored in Qdrant keyed by ``cars.id`` / ``reviews.id`` —
never in Postgres (see CLAUDE.md). SDKs are imported lazily so importing this
module needs no API key.
"""

from __future__ import annotations

from app.config import settings

# Output dimensionality of each provider's default embedding model. Used to size
# the Qdrant collections; changing the model/provider requires a re-seed.
_OPENAI_EMBEDDING_DIM = 3072  # text-embedding-3-large
_GEMINI_EMBEDDING_DIM = 768  # text-embedding-004


def _provider() -> str:
    """Which backend serves embeddings: explicit override, else follow chat."""
    if settings.embeddings_provider:
        return settings.embeddings_provider.lower()
    return "gemini" if settings.llm_provider == "gemini" else "openai"


_AUTO_DIM = _GEMINI_EMBEDDING_DIM if _provider() == "gemini" else _OPENAI_EMBEDDING_DIM
EMBEDDING_DIM = settings.embedding_dim or _AUTO_DIM

_openai_client = None
_gemini_configured = False


def _get_openai_client():
    global _openai_client
    if _openai_client is None:
        from openai import AsyncOpenAI

        # Embeddings endpoint/key default to the OpenAI chat ones but can be set
        # independently (e.g. point embeddings at a local Ollama while chat uses Groq).
        _openai_client = AsyncOpenAI(
            api_key=settings.embeddings_api_key or settings.openai_api_key,
            base_url=(settings.embeddings_base_url or settings.openai_base_url) or None,
        )
    return _openai_client


def _ensure_gemini() -> None:
    global _gemini_configured
    if not _gemini_configured:
        import google.generativeai as genai

        genai.configure(api_key=settings.embeddings_api_key or settings.gemini_api_key)
        _gemini_configured = True


async def embed_text(text: str) -> list[float]:
    return (await embed_texts([text]))[0]


async def embed_texts(texts: list[str]) -> list[list[float]]:
    if _provider() == "gemini":
        return await _embed_texts_gemini(texts)
    return await _embed_texts_openai(texts)


async def _embed_texts_openai(texts: list[str]) -> list[list[float]]:
    client = _get_openai_client()
    resp = await client.embeddings.create(model=settings.embedding_model, input=texts)
    return [item.embedding for item in resp.data]


async def _embed_texts_gemini(texts: list[str]) -> list[list[float]]:
    import google.generativeai as genai

    _ensure_gemini()
    model = settings.gemini_embedding_model
    if not model.startswith("models/"):
        model = f"models/{model}"

    result = await genai.embed_content_async(
        model=model,
        content=texts,
        task_type="retrieval_document",
    )
    embeddings = result["embedding"]
    # The API returns a flat list for a single string and a list-of-lists for a
    # batch. We always pass a list, but normalize defensively either way.
    if embeddings and isinstance(embeddings[0], int | float):
        return [embeddings]  # type: ignore[list-item]
    return embeddings
