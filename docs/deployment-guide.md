# CarCompass AI — Deployment Guide

**Version:** 1.0

---

## 1. Prerequisites

| Tool | Version / Notes |
|---|---|
| Docker & Docker Compose | Latest |
| Node.js | 20+ (for local frontend dev) |
| Python | 3.13 (for local backend dev) |
| Azure CLI | For cloud deployment |
| API Keys | OpenAI (GPT-5.5) **or** Google (Gemini 2.5 Pro), OpenAI Embeddings |

---

## 2. Environment Variables

Create a `.env` file in the project root (never commit it — store secrets in
**Azure Key Vault** for production).

```dotenv
# Backend
DATABASE_URL=postgresql+asyncpg://user:pass@postgres:5432/carcompass
REDIS_URL=redis://redis:6379/0
QDRANT_URL=http://qdrant:6333

# Auth
JWT_SECRET=change-me
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# AI
LLM_PROVIDER=openai          # openai | gemini
OPENAI_API_KEY=...
GEMINI_API_KEY=...
EMBEDDING_MODEL=text-embedding-3-large

# Storage
AZURE_BLOB_CONNECTION_STRING=...

# Frontend
# In the Docker stack the browser reaches the backend through NGINX, so this is "/api"
# (set as a build arg in docker-compose.yml). Use the absolute URL below only when
# running the frontend directly with `npm run dev` against a local backend.
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000   # dev (no Docker); Docker build uses /api
```

---

## 3. Local Development (Docker Compose)

```bash
# Build and start all services
docker compose up --build

# Run database migrations (Alembic)
docker compose exec backend alembic upgrade head

# Seed sample car catalog & reviews
docker compose exec backend python scripts/seed.py
```

**Services:** `frontend` · `backend` · `postgres` · `redis` · `qdrant` · `nginx`

**Open the app at the NGINX URL (port 8080), not the raw frontend port** — the
frontend calls the backend through the `/api` prefix, which only resolves via NGINX.
NGINX is published on `8080` because host port `80` is commonly occupied on Windows.

| Entry point | URL | Notes |
|---|---|---|
| **App (use this)** | http://localhost:8080 | Frontend + API behind NGINX |
| API via NGINX | http://localhost:8080/api | e.g. `POST /api/auth/login` |
| Backend API (direct) | http://localhost:8000 | Bypasses NGINX; for debugging |
| Swagger UI | http://localhost:8000/docs | Interactive OpenAPI UI |
| Frontend (direct) | http://localhost:3000 | ⚠️ Raw Next.js — `/api` calls 404 here |
| Qdrant dashboard | http://localhost:6333/dashboard | Vector store UI |

---

## 4. Running Without Docker (optional)

**Backend**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
# Celery worker (separate terminal)
celery -A app.worker worker --loglevel=info
```

**Frontend**
```bash
cd frontend
npm install
npm run dev
```

---

## 5. CI/CD Pipeline (GitHub Actions)

```
GitHub → Pull Request → Unit Tests → Lint → Docker Build
   → Push Image (ACR) → Deploy Azure Container Apps → Smoke Tests
```

Pipeline stages:
1. **Unit Tests** — Pytest (backend), Jest + RTL (frontend).
2. **Lint** — ruff/black (Python), ESLint/Prettier (TS).
3. **Docker Build** — multi-stage images for frontend & backend.
4. **Push Image** — to Azure Container Registry.
5. **Deploy** — to Azure Container Apps.
6. **Smoke Tests** — verify health endpoints post-deploy.

---

## 6. Azure Production Deployment

| Component | Azure Service |
|---|---|
| Containers | Azure Container Apps |
| Database | Azure Database for PostgreSQL |
| Cache | Azure Redis Cache |
| Secrets | Azure Key Vault |
| File Storage | Azure Blob Storage |
| Monitoring | Azure Monitor + Application Insights |
| Gateway | NGINX / Container Apps ingress |

High-level steps:
```bash
az login
az group create -n carcompass-rg -l <region>
az acr create -n carcompassacr -g carcompass-rg --sku Basic
# Build & push images
az acr build -r carcompassacr -t backend:latest ./backend
az acr build -r carcompassacr -t frontend:latest ./frontend
# Provision PostgreSQL, Redis, Key Vault, then deploy Container Apps
az containerapp up --name carcompass-backend --resource-group carcompass-rg ...
```

Store all secrets (`JWT_SECRET`, API keys, DB credentials) in **Key Vault** and
reference them from Container Apps — do not bake them into images.

---

## 7. Health, Monitoring & Scaling

- **Health checks:** `GET /health` (liveness) and `GET /health/ready` (readiness).
- **Metrics:** Prometheus scrape + Grafana dashboards; Application Insights for traces.
- **Scaling:** stateless backend scales horizontally; Celery workers scale independently.

### Performance Targets
| Metric | Target |
|---|---|
| API Response | < 300 ms |
| Recommendation | < 5 sec |
| Concurrent Users | 10,000+ |
| Availability | 99.9% |

---

## 8. Troubleshooting

| Symptom | Check |
|---|---|
| Backend can't reach DB | `DATABASE_URL`, postgres container health, migrations applied |
| Empty recommendations | Catalog seeded? Qdrant populated with embeddings? |
| AI timeouts | LLM API key valid? Provider rate limits? `< 5s` budget exceeded? |
| 401 errors | Token expired — call `POST /auth/refresh` |
