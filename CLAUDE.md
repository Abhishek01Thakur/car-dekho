# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Current State

The **backend is implemented** under `backend/` (FastAPI + AI layer + data layer + Celery, all 18 endpoints, 8 agents, the weighted-scoring engine). The **Next.js frontend is implemented** under `frontend/` (App Router; phases F0–F6: auth, public catalog, chat-first persona, recommendations, compare + ownership, report, plus Docker/NGINX + Jest). It is built against the verified backend contract captured in `docs/frontend-implementation-plan.md` — read that before changing the frontend. `docs/` remains the source of truth for the API contract.

The backend was built phase-by-phase against the plan in `~/.claude/plans/`. Business rules (budget ceiling, city exclusion, EV charging gate, safety/fuel/family biases) are enforced in **`backend/app/ai/scoring.py`**, not just prompts — see its tests in `backend/tests/test_scoring.py`.

Source of truth, in order:
- `docs/business-requirements.md` — what to build and the business rules that constrain it
- `docs/technical-requirements.md` — the stack, modules, endpoints, and performance targets
- `docs/architecture.md` — system layers, AI pipeline, agent orchestration (Mermaid diagrams)
- `docs/database-schema.md` — the 11-table ER model
- `docs/api-documentation.md` — REST contract with request/response shapes
- `docs/ai-agents-and-prompts.md` — agent roles, prompt library, scoring algorithm
- `docs/deployment-guide.md` — env vars, local Docker setup, Azure deployment
- `docs/backend-implementation.md` — what the implemented `backend/` actually contains, how to run/verify it, and the business-rule enforcement map
- `docs/frontend-implementation-plan.md` — the verified frontend↔backend contract and what the implemented `frontend/` contains, phase by phase

The `*-requirement.txt` files at the root are the original raw assignment specs; the `docs/*.md` files are the cleaned, canonical versions. Prefer the `docs/` versions.

## What This Project Is

**CarCompass AI** — an AI-native car buying assistant. Instead of filtering cars by hand, the user converses with an AI advisor that builds a buyer persona, then returns an explainable Top 3–5 shortlist with comparison, ownership-cost, review-summary, and variant guidance. The core differentiator is **explainability**: every recommendation must justify "why this car, why not another, why this variant."

## Planned Architecture (read `docs/architecture.md` for diagrams)

Request flow: `Next.js → NGINX → FastAPI → Business Services → AI Layer (LangGraph) → LLM / Qdrant`, with PostgreSQL (system of record), Redis (cache + Celery broker), and Azure Blob (files).

Two structural ideas drive everything and span multiple files:

1. **The AI pipeline is a fixed sequence**, not ad-hoc LLM calls (`docs/architecture.md` §2): intent detection → conversation memory → buyer persona → **structured search (Postgres hard filters) → vector search (Qdrant semantic) → review retrieval (RAG)** → LLM reasoning → recommendation → explanation → store conversation. Structured filters run *before* semantic search and *before* the LLM — this is how business rules become non-negotiable rather than suggestions.

2. **Recommendations are produced by a weighted-scoring algorithm**, not pure LLM judgment (`docs/ai-agents-and-prompts.md` §4). The LLM reasons over and explains scored candidates; it does not invent the ranking. Eight LangGraph agents are orchestrated, with the Recommendation Agent fanning out to Review Analysis, Ownership Cost, Comparison, Variant Advisor, and Explanation agents.

### Business rules that must be enforced in code, not just prompts
These are correctness requirements (`docs/business-requirements.md` §10). Enforce them in structured filtering / post-processing so the LLM cannot violate them:
- Budget is a hard ceiling — never recommend above the user's stated budget.
- Cars unavailable in the user's city are excluded entirely.
- Poor safety → lower ranking; reviews influence the score.
- Charging availability gates EV recommendations; annual running biases fuel type; future family plans bias vehicle size.

## Planned Stack & Commands

- **Frontend (not built yet):** Next.js 15 / React 19 / TypeScript / TailwindCSS / shadcn/ui / TanStack Query / Zustand / Zod — tested with Jest + React Testing Library, linted with ESLint/Prettier.
- **Backend (implemented):** FastAPI / Python 3.13 / Pydantic v2 / SQLAlchemy 2 + Alembic / Celery / Redis — tested with Pytest, linted with ruff/black.
- **AI:** LangChain over OpenAI GPT-5.5 *or* Gemini 2.5 Pro (provider selected by `LLM_PROVIDER`, OpenAI default), OpenAI embeddings, Qdrant vector store. The documented LangGraph agent topology is realized as explicit orchestration in `backend/app/ai/pipeline.py`; LLM SDKs are imported lazily so the app and tests run without keys (offline fallbacks engage).

### Full stack via Docker (from repo root)

```bash
docker compose up --build                              # backend, worker, postgres, redis, qdrant, nginx (no frontend)
docker compose exec backend alembic upgrade head       # apply DB migrations
docker compose exec backend python scripts/seed.py     # seed catalog + reviews (+ Qdrant embeddings via the configured LLM provider)
# API: http://localhost:8000/docs   ·   via NGINX: http://localhost:8080/api/...  (nginx is published on 8080; host port 80 is often taken on Windows)
```

### Backend dev without Docker (verified, from `backend/`)

```bash
python -m venv .venv && .venv\Scripts\activate          # Windows; POSIX: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000               # API
celery -A app.worker worker --loglevel=info             # background worker (needs Redis)

pytest -q                                               # full suite (DB-backed tests skip unless TEST_DATABASE_URL set)
pytest tests/test_scoring.py -q                         # business-rule unit tests (no services needed)
pytest tests/test_scoring.py::test_budget_is_a_hard_ceiling   # a single test
ruff check app tests scripts alembic                    # lint
black --check app tests scripts alembic                 # format check
```

DB-backed integration tests run only when `TEST_DATABASE_URL` (async URL) points at a reachable Postgres; otherwise they skip. CI (`.github/workflows/ci.yml`) provisions Postgres/Redis/Qdrant so the full suite + `alembic upgrade head` run there.

## Hard Constraints When Implementing

- Performance targets are part of the spec: normal APIs < 300 ms, AI responses < 5 s, 10,000+ concurrent users, 99.9% availability. Long-running work (report generation, bulk review summarization) belongs in Celery, not request handlers.
- Auth is JWT access + refresh tokens (OAuth2); secrets come from Azure Key Vault in production — never bake them into images or commit `.env`.
- The DB uses UUID PKs, `jsonb` for flexible fields (features, traits, reasons), and `timestamptz`. Embeddings live in Qdrant keyed by `cars.id` / `reviews.id`, never in Postgres.
