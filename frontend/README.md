# CarCompass AI — Frontend

Next.js 15 (App Router) + React 19 + TypeScript client for the FastAPI backend.
See `docs/frontend-implementation-plan.md` for the full plan and verified API contract.

## Run (dev)

```bash
cd frontend
npm install
cp .env.local.example .env.local   # NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
npm run dev                         # http://localhost:3000
```

The backend must be running at the configured base URL (default `http://localhost:8000`,
whose CORS allowlist already includes `http://localhost:3000`). Behind NGINX, set
`NEXT_PUBLIC_API_BASE_URL=/api`.

## Scripts
- `npm run dev` — dev server on :3000
- `npm run build` / `npm start` — production build / serve
- `npm run lint` — ESLint
- `npm test` — Jest (test setup lands in Phase F6)

## What's implemented

### Phase F0 — Foundation
- Axios client with bearer-token injection + single-flight silent refresh on `401` (`lib/api/client.ts`)
- `authStore` (Zustand): access token in memory, refresh token persisted (`lib/stores/authStore.ts`)
- Zod schemas mirroring backend Pydantic models (`lib/schemas/`)
- Auth flow: register → auto-login (register returns no tokens), login, logout
- `(app)` route group guarded by token; `/profile` reads/updates `users/me`
- shadcn-style UI primitives (`components/ui/`)

### Phase F1 — Public catalog
- `/cars` — list with debounced search (`q`), body-type/fuel/city/price filters, pagination (`GET /cars`, `/cars/search`)
- `/cars/[id]` — specs, variants, 5-year ownership breakdown
- Per-car AI review summary (`POST /reviews/summarize`) and variant guidance (`POST /variant`)
- Auth-aware `SiteHeader`; INR/lakh formatting helpers (`lib/format.ts`)

### Phase F2 — Conversation & persona (chat-first)
- `/chat` — AI advisor with message list, "Thinking…"/error states, Enter-to-send (`POST /chat`)
- `conversationStore` (persisted): reuses the returned `session_id`, accumulates `persona_updates`
- Live persona sidebar; "Build my profile" (`POST /persona`) shows derived traits

### Phase F3 — Recommendations & explainability
- `/recommendations` — Top 3–5 explainable cards (`POST /recommend`): match-score ring, reasons,
  pros/cons, suitable/unsuitable-for, 5-year ownership cost, alternatives linked to detail pages
- Batched `useCarDetails` enriches cards with names/specs (shares the `["cars", id]` cache)
- Friendly "no buyer profile yet" state (400) → links back to `/chat`; "Regenerate" action

### Phase F4 — Compare & ownership
- `/compare` — search/add cars, side-by-side dimension table + verdict (`POST /compare`);
  enforces the ≥2-cars rule client-side; flexible table renders only populated dimensions
- Interactive ownership estimator on `/cars/[id]` (`POST /ownership`): variant select +
  annual-running input, breakdown + AI summary

### Phase F5 — Report & polish
- `/report` — assembled buyer report (`GET /report`): profile, shortlist (names resolved via
  `useCarDetails`), comparison verdict, ownership total
- "Download (Markdown)" fetches `format=md` and saves client-side; surfaces the async Celery
  `artifact_task_id` ("PDF generating in the background") — no synchronous file download exists
- Polished empty states throughout; global `not-found` (404) page

### Phase F6 — Docker / NGINX / tests
- Multi-stage `Dockerfile` (Next.js `standalone` output) + `.dockerignore`
- `frontend` service wired into root `docker-compose.yml` (built with `NEXT_PUBLIC_API_BASE_URL=/api`)
- `docker/nginx.conf` serves the frontend at `/` and proxies `/api/` → backend (same origin)
- Jest + RTL + MSW configured (`jest.config.js`, `jest.setup.ts`); tests in `__tests__/`
  cover formatting (unit), schema parsing (contract), and `CarCard` (component)

> **Note:** `node_modules` lives under a OneDrive-synced path; OneDrive can lock files mid-sync
> and make `next build` (trace-collection step) stall or `next lint` throw `EBUSY`. If that
> happens, pause OneDrive sync or move the repo outside the synced folder. Builds succeed
> otherwise (verified).
