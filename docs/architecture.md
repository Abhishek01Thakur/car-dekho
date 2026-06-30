# CarCompass AI — Architecture

**Version:** 1.0

---

## 1. High-Level System Architecture

```mermaid
flowchart TD
    U[User / Browser] --> FE[Next.js 15 Frontend]
    FE -->|REST / Axios| GW[NGINX Reverse Proxy]
    GW --> API[FastAPI REST APIs]
    API --> SVC[Business Services]
    SVC --> AI[AI Layer]
    AI --> LG[LangGraph Orchestration]
    LG --> LLM[LLM: GPT-5.5 / Gemini 2.5 Pro]
    LG --> VDB[(Qdrant Vector DB)]
    SVC --> PG[(PostgreSQL)]
    SVC --> RDS[(Redis Cache)]
    API --> CEL[Celery Workers]
    CEL --> RDS
    SVC --> BLOB[(Azure Blob Storage)]
```

### Layered View

| Layer | Responsibility | Technology |
|---|---|---|
| Presentation | UI, state, forms, animations | Next.js 15, React 19, Tailwind, shadcn/ui, Zustand, TanStack Query |
| Gateway | Routing, TLS, rate limiting | NGINX |
| API | REST contracts, validation, auth | FastAPI, Pydantic v2, JWT/OAuth2 |
| Business Services | Domain logic (catalog, recommend, compare, etc.) | Python services |
| AI Layer | Agent orchestration, reasoning, RAG | LangGraph, LangChain, LLM, Qdrant |
| Async | Background jobs (reports, summaries) | Celery + Redis |
| Data | Persistence & cache | PostgreSQL, Redis, Azure Blob |

---

## 2. AI Pipeline

```mermaid
flowchart TD
    M[User Message] --> ID[Intent Detection]
    ID --> CM[Conversation Memory]
    CM --> BP[Buyer Persona]
    BP --> SS[Structured Search<br/>PostgreSQL filters]
    SS --> VS[Vector Search<br/>Qdrant]
    VS --> RR[Retrieve Reviews]
    RR --> LR[LLM Reasoning]
    LR --> REC[Recommendation]
    REC --> EX[Explanation]
    EX --> ST[Store Conversation]
```

1. **Intent Detection** — classify the user message (ask budget, compare, summarize, etc.).
2. **Conversation Memory** — load prior context for continuity.
3. **Buyer Persona** — derive/refresh the buyer profile.
4. **Structured Search** — hard filters (budget, city availability, fuel) on PostgreSQL.
5. **Vector Search** — semantic match of cars/reviews from Qdrant.
6. **Retrieve Reviews** — pull relevant review chunks for grounding (RAG).
7. **LLM Reasoning** — apply the weighted recommendation algorithm.
8. **Recommendation + Explanation** — produce ranked results with reasoning.
9. **Store Conversation** — persist for memory and analytics.

---

## 3. Agent Orchestration (LangGraph)

```mermaid
flowchart LR
    BUA[Buyer Understanding Agent] --> CMA[Conversation Memory Agent]
    CMA --> RA[Recommendation Agent]
    RA --> RAA[Review Analysis Agent]
    RA --> OCA[Ownership Cost Agent]
    RA --> CA[Comparison Agent]
    RA --> VAA[Variant Advisor Agent]
    RA --> EA[Explanation Agent]
```

See [AI Agents & Prompts](./ai-agents-and-prompts.md) for each agent's responsibility.

---

## 4. Caching Strategy

| Cached Item | TTL Strategy | Rationale |
|---|---|---|
| Popular Cars | Long / scheduled refresh | High read frequency |
| Car Details | Medium | Read-heavy, low churn |
| Recommendations | Short, keyed by persona hash | Personalized, expensive to compute |
| Embeddings | Long | Costly to regenerate |
| Conversation Context | Session-scoped | Fast memory access |

---

## 5. Deployment Topology (Azure)

```mermaid
flowchart TD
    GH[GitHub Actions CI/CD] --> ACR[Container Registry]
    ACR --> ACA[Azure Container Apps]
    ACA --> FE[frontend]
    ACA --> BE[backend]
    BE --> APG[(Azure Database for PostgreSQL)]
    BE --> ARC[(Azure Redis Cache)]
    BE --> AKV[Azure Key Vault]
    BE --> AMON[Azure Monitor / App Insights]
```

---

## 6. Cross-Cutting Concerns

- **Security:** HTTPS, JWT + refresh tokens, RBAC, rate limiting, input validation, CORS, secrets in Key Vault.
- **Observability:** Structured logs (request/AI/API), Prometheus + Grafana, Application Insights, health checks.
- **Resilience:** 99.9% availability target, stateless API for horizontal scaling, Celery for long-running tasks.
- **Performance:** < 300 ms normal APIs, < 5 s AI responses, 10,000+ concurrent users.
