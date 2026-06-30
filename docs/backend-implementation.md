# CarCompass AI — Backend Implementation

**Version:** 1.0
**Status:** Backend implemented (Next.js frontend deferred to a later plan)
**Stack:** FastAPI · Python 3.13 · Pydantic v2 · SQLAlchemy 2 + Alembic · Celery · Redis · Qdrant · PostgreSQL

This document records **what was actually built** under `backend/`, how it maps to
the specification docs, and how to run and verify it. The contract docs
(`api-documentation.md`, `database-schema.md`, `ai-agents-and-prompts.md`,
`architecture.md`) remain the source of truth; this file describes the realization.

---

## 1. Scope

Implemented end-to-end:

- All **18 REST endpoints** (`api-documentation.md`).
- All **11 database tables** (`database-schema.md`) with UUID PKs, `jsonb`, `timestamptz`.
- The **8-agent** AI flow and the **9-step pipeline** (`architecture.md` §2–3).
- The **weighted-scoring engine** with business rules enforced **in code**.
- **Celery** async workers (report generation, bulk review summarization).
- Cross-cutting: Redis caching, structured JSON logging, rate limiting, audit logs.
- **Tests** (unit + contract + integration) and a **GitHub Actions** CI pipeline.
- Local **Docker** stack (backend, worker, postgres, redis, qdrant, nginx).

**Not built:** the Next.js frontend (deferred), live cloud deployment (CI stages
stubbed for image build + smoke test).

---

## 2. Project Structure

```
backend/
  app/
    main.py                 # app factory, middleware, router mounting, /health
    config.py               # pydantic-settings (env-driven; LLM_PROVIDER etc.)
    db/
      base.py               # async engine, SessionLocal, Base, UUID/Timestamp mixins
      session.py            # get_db dependency
      models/               # user.py, car.py, buyer.py → 11 tables
    schemas/                # auth.py, user.py, car.py, ai.py (Pydantic v2 I/O)
    api/
      deps.py               # get_current_user, Pagination
      routers/              # auth, users, cars, advisor, analysis, report
    services/               # auth, persona, car, report, audit
    ai/
      provider.py           # LLM abstraction (OpenAI default | Gemini)
      embeddings.py         # OpenAI embeddings
      qdrant_client.py      # cars + reviews collections
      scoring.py            # weighted engine + business-rule filters  ← critical
      pipeline.py           # the fixed 9-step orchestrator
      prompts/              # 7 prompt templates
      agents/               # the 8 agents
    core/
      security.py           # bcrypt + JWT access/refresh
      cache.py              # Redis helpers + key builders
      logging.py            # structured JSON logging + AI-call instrumentation
      rate_limit.py         # fixed-window middleware (Redis + in-proc fallback)
      storage.py            # Azure Blob with local filesystem fallback
    worker.py               # Celery app
    tasks/                  # report.py, reviews.py
  alembic/                  # async env + 0001_initial_schema (11 tables)
  scripts/seed.py           # catalog + reviews (+ Qdrant embeddings if key set)
  tests/                    # scoring, security, contract, integration
  Dockerfile · requirements.txt · pyproject.toml · .env.example
docker-compose.yml · docker/nginx.conf · .github/workflows/ci.yml
```

---

## 3. API Endpoints (18)

| Domain | Method & Path | Auth | Handler |
|---|---|---|---|
| Auth | `POST /auth/register` | – | `routers/auth.py` |
| Auth | `POST /auth/login` | – | issues access + refresh |
| Auth | `POST /auth/refresh` | – | rotates access token |
| Auth | `POST /auth/logout` | ✔ | revokes sessions |
| Users | `GET /users/me` | ✔ | `routers/users.py` |
| Users | `PUT /users/me` | ✔ | profile update |
| Cars | `GET /cars` | – | filters + pagination |
| Cars | `GET /cars/{id}` | – | detail (+ variants, ownership); cached |
| Cars | `GET /cars/search` | – | structured keyword search |
| Advisor | `POST /chat` | ✔ | conversation turn → pipeline |
| Advisor | `POST /persona` | ✔ | build/refresh buyer profile |
| Advisor | `POST /recommend` | ✔ | scored Top 3–5 + explanation |
| Analysis | `POST /compare` | – | comparison table + verdict |
| Analysis | `POST /ownership` | – | 5-year cost breakdown |
| Analysis | `POST /reviews/summarize` | – | RAG review summary |
| Analysis | `POST /variant` | – | best-value / luxury / budget |
| Report | `GET /report` | ✔ | assembled report (+ async artifact) |
| Health | `GET /health`, `GET /health/ready` | – | liveness / readiness |

Request/response shapes mirror `api-documentation.md` exactly; a contract test
(`tests/test_contract.py`) asserts the OpenAPI surface against that list.

---

## 4. Data Layer

- **11 models** across `app/db/models/{user,car,buyer}.py`, registered on a single
  `Base.metadata`.
- Conventions: **UUID** primary keys (`uuid4`, app-side), **`jsonb`** for flexible
  fields (`features`, `dimensions`, `traits`, `preferences`, `reasons`, `pros`,
  `cons`, `car_ids`, audit `metadata`), **`timestamptz`** with server defaults.
- **Added column:** `cars.available_cities` (`jsonb` array) — makes business rule
  #2 (city exclusion) queryable via JSONB containment (`available_cities @> '["City"]'`).
- **Migration:** `alembic/versions/0001_initial_schema.py` creates all tables and
  the recommended indexes (`cars(brand, body_type, fuel)`, `cars(base_price)`,
  `reviews(car_id)`, `conversation_history(session_id)`,
  `recommendations(buyer_profile_id)`, plus FK indexes). Alembic runs async.
- **Seed:** `scripts/seed.py` inserts 6 diverse cars (petrol/diesel/electric;
  hatchback/SUV/MPV; 4–7 seats; varied safety and city availability) with variants,
  reviews, and ownership costs — enough to exercise every business rule.

Embeddings are **never** stored in Postgres — they live in Qdrant keyed by
`cars.id` / `reviews.id`.

---

## 5. AI Layer

### 5.1 Provider abstraction (`ai/provider.py`)
`LLMProvider` interface with `OpenAIProvider` (GPT-5.5, default) and
`GeminiProvider` (2.5 Pro), selected by `LLM_PROVIDER`. SDKs are **imported lazily
inside methods**, so the app and the entire test suite import and run **without API
keys**; `complete_json` tolerates markdown-fenced / embedded JSON and degrades to
`{}`.

### 5.2 The 8 agents (`ai/agents/`)
`Buyer Understanding → Conversation Memory → Recommendation`, with Recommendation
fanning out to `Review Analysis`, `Ownership Cost`, `Comparison`, `Variant Advisor`,
and `Explanation`. Each agent has a deterministic **offline fallback** so the
pipeline produces useful output even with no LLM configured.

> **Design note:** the documented LangGraph topology is realized as **explicit
> orchestration** in `ai/pipeline.py` (agents are LangGraph-compatible callables),
> not a literal `langgraph.StateGraph`. This keeps the app importable and
> unit-testable without the heavy LangChain stack. A `StateGraph` wrapper can be
> layered on later without touching the agents.

### 5.3 The 9-step pipeline (`ai/pipeline.py`)
`intent detection → conversation memory → buyer persona → structured search
(Postgres hard filters) → vector search (Qdrant) → review retrieval (RAG) → LLM
reasoning over scored candidates → recommendation + explanation → store
conversation`. **Structured filters run before vector search and before the LLM** —
that ordering is what makes the business rules non-negotiable.

### 5.4 Scoring engine (`ai/scoring.py`) — the correctness core
The LLM does **not** invent the ranking. Two layers:

1. **`apply_hard_filters` (elimination):** budget ceiling, city availability, EV
   charging gate.
2. **`score_candidates` (weighted soft scoring)** across 11 dimensions
   (budget, safety, mileage, ownership, resale, review, features, brand, fuel-fit,
   size-fit), with biases: poor safety → lower rank, reviews influence score,
   annual running biases fuel, family plans bias seats/size. Returns ranked
   `ScoredCandidate`s; `top_n` clamps the shortlist to 3–5.

`build_candidate` adapts ORM rows into the engine's plain-dict inputs, keeping the
engine decoupled and trivially testable.

---

## 6. Async Workers (Celery)

`app/worker.py` defines the Celery app (Redis broker/backend). Tasks:

- `reports.generate` (`tasks/report.py`) — assembles the report from the DB,
  optionally polishes prose via the Report prompt, renders markdown, and stores the
  artifact via `core/storage.py` (Azure Blob in prod, local filesystem in dev).
- `reviews.summarize_bulk` (`tasks/reviews.py`) — off-request review summarization
  for pre-warming popular cars.

`GET /report` assembles a JSON report **synchronously** (fast) and **best-effort
enqueues** the artifact task; if the broker is down the request still succeeds.

---

## 7. Cross-cutting Concerns

| Concern | Module | Notes |
|---|---|---|
| Caching | `core/cache.py` | TTL tiers: popular cars (long), car details (medium), recommendations (short, persona-hash key), conversation (session). Degrades to no-op on cache outage. |
| Logging | `core/logging.py` | Structured JSON; per-request log middleware; `log_ai_call` captures model/latency/tokens/retrieved-context. |
| Rate limiting | `core/rate_limit.py` | Fixed-window per IP via Redis `INCR`/`EXPIRE`; in-process fallback; 429 with `Retry-After`. |
| Auth | `core/security.py` | bcrypt hashing; JWT access + refresh; refresh tokens stored as SHA-256 hashes in `user_sessions`; logout revokes. |
| Audit | `services/audit_service.py` | Writes to `audit_logs` (register/logout, extensible). |
| Storage | `core/storage.py` | Azure Blob with local filesystem fallback. |

---

## 8. Configuration

`app/config.py` (pydantic-settings) reads env per `deployment-guide.md` §2:
`DATABASE_URL`, `REDIS_URL`, `QDRANT_URL`, `JWT_*`, `LLM_PROVIDER`,
`OPENAI_API_KEY`, `GEMINI_API_KEY`, `OPENAI_MODEL`, `GEMINI_MODEL`,
`EMBEDDING_MODEL`, `AZURE_BLOB_CONNECTION_STRING`, CORS origins, rate limit.
`.env` is git-ignored; `.env.example` documents the variables; production secrets
come from Azure Key Vault.

---

## 9. Running It

### Docker (from repo root)
```bash
docker compose up --build                            # backend, worker, postgres, redis, qdrant, nginx
docker compose exec backend alembic upgrade head     # migrations
docker compose exec backend python scripts/seed.py   # seed (+ embeddings if OPENAI_API_KEY set)
# Swagger: http://localhost:8000/docs   ·   via NGINX: http://localhost/api/...
```

### Without Docker (from `backend/`)
```bash
python -m venv .venv && .venv\Scripts\activate        # POSIX: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
celery -A app.worker worker --loglevel=info           # needs Redis
```

---

## 10. Testing & CI

| Suite | File | Needs services? |
|---|---|---|
| Business rules | `tests/test_scoring.py` | No — pure engine |
| Security | `tests/test_security.py` | No |
| API contract | `tests/test_contract.py` | No — OpenAPI surface |
| Integration (golden path) | `tests/test_api_integration.py` | Yes — skips unless `TEST_DATABASE_URL` set |

```bash
pytest -q                                             # full suite (integration skips w/o DB)
pytest tests/test_scoring.py -q                       # business-rule unit tests
ruff check app tests scripts alembic                  # lint
black --check app tests scripts alembic               # format check
```

**Local status:** 15 passed, 3 skipped (integration — no local Postgres), ruff +
black clean. **CI** (`.github/workflows/ci.yml`) provisions Postgres/Redis/Qdrant,
runs lint + `alembic upgrade head` + the full suite (integration included), then
builds the Docker image and smoke-tests `/health`.

---

## 11. Business Rules → Enforcement Map

| Rule (`business-requirements.md` §10) | Enforced in | How |
|---|---|---|
| Budget never exceeded | `scoring.passes_hard_rules` + `recommendation.gather_candidates` | SQL `base_price <= budget_max` and hard filter |
| City-unavailable excluded | same | SQL JSONB containment + hard filter |
| Poor safety → lower rank | `scoring.score_candidates` | `safety` dimension, weight boosted by `safety_priority` |
| Reviews influence score | `scoring` + `recommendation._review_sentiment` | `review` dimension from avg rating |
| Charging gates EV | `scoring.passes_hard_rules` | EV dropped when `charging_available is False` |
| Annual running biases fuel | `scoring._fuel_fit` | high km → diesel/EV, low km → petrol/CNG |
| Family plans bias size | `scoring._size_fit` | needed seats from `family_size` / `future_family_plans` |

These are verified by `tests/test_scoring.py`.

---

## 12. Known Gaps / Follow-ups

- **Live DB run** (`alembic upgrade head` + integration tests) executes in CI and
  via `docker compose`; the migration was additionally verified by offline SQL
  rendering during development.
- **LangGraph** is realized as explicit orchestration (see §5.2); a `StateGraph`
  wrapper is an optional later refinement.
- **Vector search / RAG** is wired (Qdrant client + seed embeddings) and used when
  an embedding key is present; the structured candidate set remains authoritative.
- **Frontend** (Next.js) and **cloud deployment** are out of scope for this phase.
