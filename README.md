# CarCompass AI

**AI-Native Personalized Car Buying Assistant**

> Helping users move from *"I don't know what car to buy"* to *"I'm confident in my decision."*

CarCompass AI is an intelligent car recommendation platform that transforms the
traditional car discovery process into an AI-guided buying journey. Instead of
manually filtering hundreds of cars, users interact with an **AI Buying Advisor**
that understands their needs, budget, driving habits, and future plans before
recommending a personalized shortlist — with transparent reasoning, ownership
cost estimation, comparison reports, review summaries, and variant guidance.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| 🗣️ AI Buying Conversation | Dynamic, natural-language interview to capture buyer intent |
| 🧬 Buyer Persona Generation | Builds an intelligent profile (e.g., *Budget Conscious, Family Friendly, City Driver*) |
| 🎯 Personalized Recommendations | Top 3–5 cars with match score, pros, cons, and reasoning |
| 🔍 Explainable AI | Explains *why this car*, *why not another*, *why this variant* |
| ⚖️ Smart Comparison | Side-by-side comparison across price, safety, mileage, cost & more |
| 📝 AI Review Summarizer | Condenses thousands of reviews into sentiment & common complaints |
| 💰 Ownership Cost Calculator | 5-year cost estimate (fuel, insurance, maintenance, depreciation) |
| 🚗 Variant Recommendation | Best-value, luxury, and budget variant guidance |
| 🧠 Conversation Memory | Remembers context and updates recommendations dynamically |
| 📄 AI Report Generation | Downloadable buyer report with full reasoning |

---

## 🏗️ Tech Stack

**Frontend:** Next.js 15 · React 19 · TypeScript · TailwindCSS · shadcn/ui · TanStack Query · Zustand · Framer Motion · React Hook Form · Zod · Axios

**Backend:** FastAPI · Python 3.13 · Pydantic v2 · SQLAlchemy · Alembic · Uvicorn · Gunicorn · Celery · Redis

**AI:** LangGraph · LangChain · Qdrant (vector DB) · provider-agnostic LLM layer over an OpenAI-compatible API

- **Chat / reasoning LLM — bring your own key/subscription.** Works with any OpenAI-compatible provider via `OPENAI_BASE_URL`: **OpenAI · Groq · OpenRouter · Anthropic Claude · DeepSeek · Mistral · xAI Grok · Ollama / LM Studio (local)** — plus **Google Gemini** natively. Selected in `.env` (`LLM_PROVIDER` / `OPENAI_BASE_URL` / `OPENAI_MODEL`); see [`.env.example`](./.env.example) for copy-paste presets. Default for local dev is **Ollama — Llama 3.1 8B** (free, offline).
- **Embeddings (independent of the chat provider):** OpenAI `text-embedding-3-*` · Gemini `text-embedding-004` · Ollama `nomic-embed-text`. Configure separately via `EMBEDDINGS_PROVIDER` / `EMBEDDINGS_BASE_URL` so a chat-only provider (Groq, Claude, …) can still power semantic search.

**Data & Infra:** PostgreSQL · Redis · Azure Blob Storage · Docker · Docker Compose · GitHub Actions · Azure Container Apps · NGINX

---

## 📚 Documentation

| Document | Purpose |
|---|---|
| [Business Requirements](./docs/business-requirements.md) | Vision, goals, functional & business rules |
| [Technical Requirements](./docs/technical-requirements.md) | Stack, modules, endpoints, performance targets |
| [Architecture](./docs/architecture.md) | System architecture & AI pipeline |
| [API Documentation](./docs/api-documentation.md) | REST endpoints reference |
| [Database Schema (ER)](./docs/database-schema.md) | Tables and relationships |
| [AI Agents & Prompts](./docs/ai-agents-and-prompts.md) | Agent roles & prompt engineering |
| [Backend Implementation](./docs/backend-implementation.md) | What was built in `backend/`, how to run & verify it |
| [Deployment Guide](./docs/deployment-guide.md) | Local setup & cloud deployment |

---

## 🚀 Quick Start

**1. Clone the repo**

```bash
git clone <repo-url>
cd Car-dekho
```

**2. Create your `.env` and add an AI provider key** *(required for the AI advisor)*

The app needs an LLM key/endpoint to power the advisor. Copy the template and fill in
**one** provider. `.env` is gitignored, so your keys stay local — never commit it.

```bash
cp .env.example .env
```

<details open>
<summary><b>Example: using Google Gemini (free tier)</b></summary>

1. Get a free API key at **https://aistudio.google.com** → *Get API key* (it starts with `AIzaSy…`).
2. Open `.env` and set these lines (format matters: `KEY=VALUE`, **no spaces around `=`**):

```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=AIzaSy...your-key-here...
GEMINI_MODEL=gemini-2.5-flash
GEMINI_EMBEDDING_MODEL=text-embedding-004
EMBEDDING_DIM=768
JWT_SECRET=change-me-to-a-random-string
```

3. Comment out / remove the default **Ollama** block so it doesn't take precedence.

</details>

> **Gemini is just one example — the `.env.example` file already ships ready-to-use
> templates for many other LLMs.** Open it and you'll find copy-paste preset blocks for
> **OpenAI, Groq, OpenRouter, Anthropic Claude, DeepSeek, Mistral, xAI Grok, Ollama /
> LM Studio (local, free), and Google Gemini**. To switch providers, just **uncomment the
> block you want and fill in its key** (comment out the others) — no code changes needed.
>
> Notes: hosted providers need an internet connection without TLS interception; on a
> locked-down corporate network use the local **Ollama** option. Chat-only providers
> (Groq, Claude, xAI, …) have no embeddings API, so the file also includes `EMBEDDINGS_*`
> recipes to route embeddings to a separate backend (e.g. Gemini or Ollama).

**3. Start all services**

```bash
docker compose up --build
```

Services started: `frontend` · `backend` · `postgres` · `redis` · `qdrant` · `nginx`

**4. Apply migrations and seed the catalog**

```bash
docker compose exec backend alembic upgrade head
docker compose exec backend python scripts/seed.py
```

**Open the app at the NGINX URL below (port 8080), not the raw frontend port.** The
frontend talks to the backend through the `/api` prefix, which only resolves when
served via NGINX. (NGINX is published on `8080` because host port `80` is commonly
occupied on Windows.)

| Entry point | URL | Notes |
|---|---|---|
| **App (use this)** | http://localhost:8080 | Frontend + API behind NGINX |
| API via NGINX | http://localhost:8080/api | e.g. `POST /api/auth/login` |
| Backend API (direct) | http://localhost:8000 | Bypasses NGINX; for debugging |
| API Docs (Swagger) | http://localhost:8000/docs | Interactive OpenAPI UI |
| Frontend (direct) | http://localhost:3000 | ⚠️ Raw Next.js — `/api` calls 404 here |

See the [Deployment Guide](./docs/deployment-guide.md) for environment configuration and cloud deployment.

---

## 📁 Repository Structure

```
.
├── frontend/          # Next.js 15 application
├── backend/           # FastAPI application
├── docker/            # Dockerfiles & compose configs
├── infrastructure/    # IaC / Azure resources
├── docs/              # Project documentation
├── prompts/           # LLM prompt templates
├── scripts/           # Utility & seed scripts
└── tests/             # Test suites
```

---

## 🎯 Success Criteria

- Users receive **personalized** and **explainable** recommendations
- Users trust AI suggestions and reduce decision time
- High engagement with production-ready, scalable architecture

---

*Version 1.0 · Owner: Product Team · Prepared for the CarDekho AI-Native Take-Home Assignment*
