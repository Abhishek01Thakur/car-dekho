# CarCompass AI — Technical Requirements

**Version:** 1.0

---

## 1. Technology Stack

### Frontend
Next.js 15 · React 19 · TypeScript · TailwindCSS · shadcn/ui ·
React Query (TanStack Query) · Zustand · Framer Motion · React Hook Form · Zod · Axios

### Backend
FastAPI · Python 3.13 · Pydantic v2 · SQLAlchemy · Alembic · Uvicorn · Gunicorn ·
Celery · Redis

### AI
LangGraph · LangChain · OpenAI GPT-5.5 *or* Gemini 2.5 Pro · OpenAI Embeddings ·
Sentence Transformers *(optional)*

### Vector Database
Qdrant

### Database
PostgreSQL

### Authentication
JWT · OAuth2 · Refresh Tokens

### Caching
Redis

### File Storage
Azure Blob Storage

### Deployment
Docker · Docker Compose · GitHub Actions · Azure Container Apps ·
Azure Database for PostgreSQL · Azure Redis Cache · Azure Key Vault · NGINX

---

## 2. System Architecture

```
Next.js
   ↓
FastAPI REST APIs
   ↓
Business Services
   ↓
AI Layer
   ↓
LangGraph
   ↓
LLM
   ↓
Qdrant
   ↓
PostgreSQL
   ↓
Redis
```

See [Architecture](./architecture.md) for a detailed view.

---

## 3. Backend Modules

- Authentication
- User Management
- Car Catalog
- Recommendation Engine
- Buyer Persona
- Conversation Manager
- Comparison Engine
- Ownership Calculator
- Variant Advisor
- Review Summarizer
- Prompt Management
- Report Generator
- Notification Service

---

## 4. AI Agents

- Buyer Understanding Agent
- Recommendation Agent
- Review Analysis Agent
- Comparison Agent
- Ownership Cost Agent
- Explanation Agent
- Variant Advisor Agent
- Conversation Memory Agent

See [AI Agents & Prompts](./ai-agents-and-prompts.md) for details.

---

## 5. API Endpoints

See [API Documentation](./api-documentation.md) for the full reference.

| Domain | Method & Path |
|---|---|
| Auth | `POST /auth/register`, `POST /auth/login`, `POST /auth/logout`, `POST /auth/refresh` |
| Users | `GET /users/me`, `PUT /users/me` |
| Cars | `GET /cars`, `GET /cars/{id}`, `GET /cars/search` |
| Recommendations | `POST /recommend` |
| Comparison | `POST /compare` |
| Conversation | `POST /chat` |
| Persona | `POST /persona` |
| Ownership | `POST /ownership` |
| Reviews | `POST /reviews/summarize` |
| Variant | `POST /variant` |
| Reports | `GET /report` |

---

## 6. Database Tables

`users` · `cars` · `car_variants` · `reviews` · `ownership_cost` ·
`buyer_profiles` · `recommendations` · `conversation_history` ·
`comparison_history` · `user_sessions` · `audit_logs`

See [Database Schema](./database-schema.md) for the ER model.

---

## 7. AI Pipeline

```
User Message
   ↓
Intent Detection
   ↓
Conversation Memory
   ↓
Buyer Persona
   ↓
Structured Search
   ↓
Vector Search
   ↓
Retrieve Reviews
   ↓
LLM Reasoning
   ↓
Recommendation
   ↓
Explanation
   ↓
Store Conversation
```

---

## 8. Recommendation Algorithm

Weighted scoring across the following dimensions:

- Budget Match
- Safety
- Mileage
- Ownership Cost
- Maintenance
- Resale
- Review Sentiment
- Feature Match
- Brand Preference
- Driving Pattern
- Future Plans

---

## 9. AI Prompt Engineering

System Prompt · Conversation Prompt · Recommendation Prompt · Comparison Prompt ·
Review Prompt · Ownership Prompt · Report Prompt

---

## 10. Caching Strategy (Redis)

- Popular Cars
- Car Details
- Recommendations
- Embeddings
- Conversation Context

---

## 11. Logging

Structured Logging · Request Logs · AI Logs · API Logs · Performance Metrics · Error Logs

---

## 12. Monitoring

Azure Monitor · Application Insights · Health Checks · Prometheus · Grafana

---

## 13. Security

HTTPS · JWT · Password Hashing · Role-Based Access · Rate Limiting ·
SQL Injection Protection · CORS · Input Validation · Secrets in Azure Key Vault

---

## 14. CI/CD

```
GitHub → Pull Request → Unit Tests → Lint → Docker Build
   → Push Image → Deploy Azure Container Apps → Smoke Tests
```

---

## 15. Testing

**Frontend:** Jest · React Testing Library
**Backend:** Pytest · Integration Testing · API Testing · Load Testing · Security Testing

---

## 16. Docker Services

`frontend` · `backend` · `postgres` · `redis` · `qdrant` · `nginx`

---

## 17. Folder Structure

```
frontend/
backend/
docker/
infrastructure/
docs/
prompts/
scripts/
tests/
```

---

## 18. Performance Targets

| Metric | Target |
|---|---|
| API Response | < 300 ms |
| Recommendation | < 5 sec |
| Concurrent Users | 10,000+ |
| Availability | 99.9% |

---

## 19. Future Roadmap

Voice Assistant · Realtime Dealer Pricing · ML Recommendation Feedback Loop ·
Personalized Fine-Tuned Models · Image-Based Car Search · Multilingual AI ·
Dealer Dashboard · Admin Dashboard · Analytics Platform

---

## 20. Deliverables

Source Code · Docker Compose · README · API Documentation · Architecture Diagram ·
ER Diagram · Prompt Documentation · Deployment Guide · Testing Report ·
Business Requirements · Technical Requirements · Demo Video
