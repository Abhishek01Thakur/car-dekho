# CarCompass AI — API Documentation

**Version:** 1.0
**Base URL:** `/api` (proxied via NGINX) · Interactive docs at `/docs` (Swagger) and `/redoc`

All requests and responses use `application/json`. Authenticated endpoints require a
`Authorization: Bearer <access_token>` header.

---

## Conventions

| | |
|---|---|
| Auth | JWT access token + refresh token (OAuth2 password / bearer flow) |
| Errors | RFC-style JSON: `{ "detail": "<message>" }` with appropriate HTTP status |
| Validation | Pydantic v2 — `422 Unprocessable Entity` on invalid payloads |
| Rate Limiting | Applied per IP / per user |

---

## Authentication

### `POST /auth/register`
Create a new user account.
```jsonc
// Request
{ "email": "user@example.com", "password": "••••••••", "full_name": "Jane Doe" }
// Response 201
{ "id": "uuid", "email": "user@example.com", "full_name": "Jane Doe" }
```

### `POST /auth/login`
Authenticate and receive tokens.
```jsonc
// Request
{ "email": "user@example.com", "password": "••••••••" }
// Response 200
{ "access_token": "jwt", "refresh_token": "jwt", "token_type": "bearer" }
```

### `POST /auth/logout`
Invalidate the current session / refresh token. **Auth required.** → `204`

### `POST /auth/refresh`
Exchange a refresh token for a new access token.
```jsonc
// Request
{ "refresh_token": "jwt" }
// Response 200
{ "access_token": "jwt", "token_type": "bearer" }
```

---

## Users

### `GET /users/me`
Return the authenticated user's profile. **Auth required.**

### `PUT /users/me`
Update the authenticated user's profile. **Auth required.**
```jsonc
{ "full_name": "Jane Doe", "city": "Mumbai", "state": "MH" }
```

---

## Cars

### `GET /cars`
List cars with pagination & filters.
*Query params:* `page`, `page_size`, `brand`, `body_type`, `fuel`, `min_price`, `max_price`, `city`.

### `GET /cars/{id}`
Return full details for a single car (specs, variants, ownership cost).

### `GET /cars/search`
Structured + semantic search.
*Query params:* `q` (natural language), plus the filters above.

---

## Recommendations

### `POST /recommend`
Generate the personalized Top 3–5 recommendations.
```jsonc
// Request
{ "session_id": "uuid", "buyer_profile_id": "uuid" }
// Response 200
{
  "recommendations": [
    {
      "car_id": "uuid",
      "match_score": 92,
      "reasons": ["Fits budget", "5-star safety"],
      "pros": ["Low running cost"],
      "cons": ["Limited boot space"],
      "suitable_for": ["City Driver", "Family"],
      "unsuitable_for": ["Off-road"],
      "expected_ownership_cost": { "five_year_total": 850000, "currency": "INR" },
      "alternatives": ["uuid", "uuid"]
    }
  ]
}
```

---

## Comparison

### `POST /compare`
Compare 2+ cars across all dimensions and return a verdict.
```jsonc
// Request
{ "car_ids": ["uuid", "uuid"] }
// Response 200
{
  "dimensions": ["price", "mileage", "safety", "features", "performance",
                  "maintenance", "resale", "ownership_cost"],
  "rows": [ /* per-car values per dimension */ ],
  "verdict": "Car A offers better value for a city family buyer."
}
```

---

## Conversation

### `POST /chat`
Send a message to the AI Buying Advisor. Maintains conversation memory.
```jsonc
// Request
{ "session_id": "uuid", "message": "I need a family car under 15 lakh" }
// Response 200
{
  "reply": "Got it — how many passengers do you usually carry?",
  "intent": "collect_requirements",
  "persona_updates": { "family_friendly": true },
  "session_id": "uuid"
}
```

---

## Persona

### `POST /persona`
Generate or refresh the buyer persona from the conversation so far.
```jsonc
// Response 200
{
  "buyer_profile_id": "uuid",
  "traits": ["Budget Conscious", "Safety Focused", "City Driver"],
  "derived_preferences": { "budget_max": 1500000, "fuel": "petrol" }
}
```

---

## Ownership

### `POST /ownership`
Estimate the 5-year ownership cost for a car/variant.
```jsonc
// Request
{ "car_id": "uuid", "variant_id": "uuid", "annual_running_km": 12000 }
// Response 200
{
  "fuel_cost": 360000, "insurance": 90000, "maintenance": 80000,
  "service": 60000, "depreciation": 400000, "five_year_total": 990000,
  "currency": "INR"
}
```

---

## Reviews

### `POST /reviews/summarize`
Summarize reviews for a car into structured sentiment.
```jsonc
// Request
{ "car_id": "uuid" }
// Response 200
{
  "positive": ["Comfortable ride"],
  "negative": ["Road noise at highway speed"],
  "common_complaints": ["Infotainment lag"],
  "overall_sentiment": "Positive (4.2/5)"
}
```

---

## Variant

### `POST /variant`
Recommend best-value / luxury / budget variants with feature differences.
```jsonc
// Request
{ "car_id": "uuid" }
// Response 200
{
  "best_value": { "variant_id": "uuid", "why": "Best feature-per-rupee" },
  "luxury": { "variant_id": "uuid" },
  "budget": { "variant_id": "uuid" },
  "feature_differences": [ /* … */ ]
}
```

---

## Reports

### `GET /report`
Generate a downloadable buyer report (profile, recommendation, comparison,
ownership cost, reasoning). **Auth required.**
*Query params:* `session_id`, `format` (`pdf` | `json`).

---

## Endpoint Summary

| Domain | Endpoints |
|---|---|
| Auth | `POST /auth/register` · `POST /auth/login` · `POST /auth/logout` · `POST /auth/refresh` |
| Users | `GET /users/me` · `PUT /users/me` |
| Cars | `GET /cars` · `GET /cars/{id}` · `GET /cars/search` |
| Recommendations | `POST /recommend` |
| Comparison | `POST /compare` |
| Conversation | `POST /chat` |
| Persona | `POST /persona` |
| Ownership | `POST /ownership` |
| Reviews | `POST /reviews/summarize` |
| Variant | `POST /variant` |
| Reports | `GET /report` |
