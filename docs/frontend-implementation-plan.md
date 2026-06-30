# CarCompass AI — Frontend Implementation Plan

**Version:** 1.0
**Status:** Complete — F0–F6 delivered. Frontend builds, tests pass, and runs in the full Docker stack behind NGINX.
**Scope:** Build the Next.js 15 frontend and wire it to the implemented FastAPI backend under `backend/`.

> This plan is grounded in the **actual backend implementation** (routers, Pydantic
> schemas, `main.py`, `docker/nginx.conf`, `docker-compose.yml`), not only the docs.
> Where the live contract differs from `docs/api-documentation.md`, the code wins and
> the discrepancy is flagged below.

---

## 0. Verified backend contract (read this first)

### Transport & routing
- FastAPI mounts routers at **root** (`settings.api_prefix == ""`). NGINX exposes them
  under `/api/` and **strips the prefix** (`proxy_pass http://backend/`):
  - Dev (direct): `http://localhost:8000/auth/login`
  - Prod (via NGINX): `http://localhost/api/auth/login`
  - → Frontend keeps **relative paths** (`/auth/login`); only the **base URL** changes per env.
- CORS allowlist: `http://localhost:3000`, `allow_credentials=True`. Auth is sent via
  `Authorization: Bearer <token>` (**not cookies**).
- Rate limit: **120 req/min**; handle `429`.
- Errors: `{ "detail": "<message>" }`. Validation: `422` with Pydantic's structured `detail` array.

### Auth (JWT bearer)
| Endpoint | Shape | Notes |
|---|---|---|
| `POST /auth/register` | → `201 {id, email, full_name}` | **No tokens returned** — must login after. `password` 8–128 chars. |
| `POST /auth/login` | `{email, password}` → `{access_token, refresh_token, token_type}` | |
| `POST /auth/refresh` | `{refresh_token}` → `{access_token, token_type}` | **No new refresh token** issued. |
| `POST /auth/logout` | → `204` | Auth required. |

- Access token TTL **30 min**, refresh token **7 days** → silent-refresh required.

### Auth-required vs public (critical split)
| Auth required (Bearer) | Public |
|---|---|
| `GET/PUT /users/me` | `GET /cars`, `GET /cars/{id}`, `GET /cars/search` |
| `POST /chat`, `POST /persona`, `POST /recommend` | `POST /compare`, `POST /ownership` |
| `GET /report` | `POST /reviews/summarize`, `POST /variant` |

### Endpoint details (with doc discrepancies flagged)
- **`POST /chat`** — req `{session_id?, message}` → `{reply, intent, persona_updates, session_id}`.
  `session_id` is optional on the first turn; **the response returns it** — reuse it for all
  subsequent turns so conversation memory works.
- **`POST /persona`** — req `{session_id?, preferences}` → `{buyer_profile_id, traits, derived_preferences}`.
  Builds a profile from a `preferences` dict.
- **`POST /recommend`** — req `{session_id?, buyer_profile_id?, limit=5}` → `{recommendations:[...]}`.
  ⚠️ Docs imply IDs are required; **both are optional** — backend falls back to the user's latest
  `buyer_profile`. Each item: `{car_id, match_score, reasons[], pros[], cons[], suitable_for[],
  unsuitable_for[], expected_ownership_cost{five_year_total,currency}, alternatives[]}`.
- **`POST /compare`** — req `{car_ids[], session_id?}` → `{dimensions[], rows[], verdict}`.
  ⚠️ Requires **≥2 valid car_ids** or returns `400`.
- **`POST /ownership`** — req `{car_id, variant_id?, annual_running_km?}` →
  `{fuel_cost, insurance, maintenance, service, depreciation, five_year_total, annual_running_km, currency, summary?}`.
- **`POST /reviews/summarize`** — req `{car_id}` → `{positive[], negative[], common_complaints[], overall_sentiment}`.
- **`POST /variant`** — req `{car_id}` → `{best_value?, luxury?, budget?, feature_differences[]}`.
- **`GET /cars`** — query `page, page_size, brand, body_type, fuel, min_price, max_price, city, q`
  → `{items[], page, page_size, total}`. ⚠️ `CarOut` also includes `seats`, `resale_value`,
  `available_cities` (docs omit these). `page_size` capped at 100.
- **`GET /cars/{id}`** → `CarDetailOut` = `CarOut` + `variants[]` + `ownership_costs[]`.
- **`GET /cars/search`** — `q` is **required**; same filters/response as `/cars`.
- **`GET /report`** — query `format=json|pdf|md` (⚠️ docs say only pdf/json), `session_id?`
  → `{sections, markdown?, artifact_task_id?}`. pdf/md are rendered **asynchronously** by Celery
  (`artifact_task_id`) — there is **no synchronous file download**.
- **`GET /users/me`** → `{id, email, full_name?, city?, state?, role}`. **`PUT /users/me`** —
  `{full_name?, city?, state?}`.
- Health: `GET /health`, `GET /health/ready`.

---

## 1. Stack
Next.js 15 (App Router) · React 19 · TypeScript · TailwindCSS · shadcn/ui · TanStack Query ·
Zustand · React Hook Form · Zod · Axios · Framer Motion. Tests: Jest + React Testing Library + MSW.
Lint/format: ESLint + Prettier.

---

## 2. Folder structure (`frontend/`)
```
frontend/
├── app/
│   ├── (auth)/login, /register
│   ├── (app)/chat, /recommendations, /cars/[id], /compare, /profile, /report
│   ├── layout.tsx, providers.tsx, globals.css, page.tsx (landing)
├── lib/
│   ├── api/        client.ts, auth.ts, users.ts, cars.ts, advisor.ts, analysis.ts, report.ts
│   ├── schemas/    Zod mirrors of backend Pydantic models
│   ├── hooks/      TanStack Query hooks
│   ├── stores/     authStore.ts, conversationStore.ts
│   └── utils.ts    cn() etc.
├── components/     ui/ (shadcn), chat/, recommendations/, compare/, car/, report/
└── __tests__/
```

---

## 3. API client (`lib/api/client.ts`)
- Axios instance, `baseURL = NEXT_PUBLIC_API_BASE_URL`.
- Request interceptor injects `Authorization: Bearer` from `authStore`.
- Response interceptor: on `401`, single-flight `POST /auth/refresh`, update access token, replay
  once; on failure clear auth → `/login`. Concurrent 401s share one refresh promise.
- Normalize errors to `ApiError {status, detail, fieldErrors?}`; map `422` arrays to RHF field errors.
- Access token in memory (Zustand); refresh token in `localStorage` (persist). XSS trade-off
  documented — revisit if backend adds an httpOnly refresh cookie.

---

## 4. Types & validation
Hand-written Zod schemas mirror the Pydantic models; TS types via `z.infer`. Responses are parsed
so contract drift fails loudly. Follow-up option: generate from `/openapi.json` via `openapi-typescript`.

---

## 5. Server-state hooks (TanStack Query)
`useCars`, `useCarSearch`, `useCar`, `useSendMessage`, `useBuildPersona`, `useRecommend`,
`useCompare`, `useOwnership`, `useReviewSummary`, `useVariants`, `useMe`/`useUpdateMe`, `useReport`.
AI mutations (`/chat`, `/recommend`) honor the **<5 s** budget with skeletons + generous timeout.

## 6. Client state (Zustand)
- `authStore`: `{accessToken, refreshToken, user, isAuthenticated, login, logout, setTokens}`.
- `conversationStore`: `{sessionId, messages[], personaUpdates, append}` — persists the
  `session_id` returned by `/chat` and sends it on every turn.

---

## 7. Pages (user journey: Landing → Conversation → Profile → Recommendation → Comparison → Ownership → Variant → Report)
1. Landing `/` (public)
2. `/login`, `/register` (register → then login)
3. `/chat` — AI advisor; live persona sidebar from `persona_updates`
4. `/profile` — `users/me` + persona traits/preferences
5. `/recommendations` — Top 3–5 explainable cards (score, reasons, pros/cons, suitable-for, 5-yr cost, alternatives)
6. `/cars/[id]` — specs, variants, ownership, review summary
7. `/compare` — ≥2 cars → dimension table + verdict
8. `/report` — JSON inline; pdf/md via async Celery artifact

Authed pages sit under an `(app)` layout that guards the token and redirects to `/login`.

---

## 8. Environment & Docker
- `.env.local`: `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000` (matches CORS). Use `/api`
  when served behind NGINX.
- Add `frontend` service + Dockerfile to `docker-compose.yml` (currently backend-only); extend
  `docker/nginx.conf` with a `location /` → frontend upstream (`/api/` → backend already wired).

---

## 9. Phased delivery
- **F0 — Foundation:** scaffold, Tailwind/shadcn, providers, axios client + refresh, authStore,
  Zod (auth/user), login/register/profile, `(app)` guard. *Exit: register/login/refresh + `/users/me` work against live backend.*
- **F1 — Catalog (public):** `/cars` list+filters+pagination, `/cars/[id]`, review summary, variants.
- **F2 — Conversation & persona:** chat UI + conversation store + persona sidebar.
- **F3 — Recommendations & explainability.**
- **F4 — Compare + Ownership.**
- **F5 — Report + profile polish + responsive/a11y.**
- **F6 — Docker/NGINX integration + CI (Jest/RTL, ESLint).**

---

## 10. Testing
Jest + RTL components; MSW stubs the API at the contract boundary. A contract test validates
fixtures against the Zod schemas. Every query has loading/error/empty states; AI calls handle
timeout + `429`.

---

## 11. Open questions / risks
1. ~~Persona vs chat as the recommendation driver~~ — **RESOLVED (chat-first)**, confirmed
   2026-06-30. `/persona` is an explicit "build my profile" step layered on the conversation.
2. **Refresh-token storage** — bearer tokens in `localStorage` are XSS-exposed; consider an
   httpOnly refresh cookie on the backend.
3. **Report download is async** (Celery) — UI must poll/notify, not block on a file.
4. **No `forgot-password` / Google login endpoints** exist yet — don't build UI calling them.
