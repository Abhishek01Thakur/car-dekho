# CarCompass AI — Database Schema (ER Model)

**Version:** 1.0
**Engine:** PostgreSQL

---

## Entity-Relationship Diagram

```mermaid
erDiagram
    users ||--o{ user_sessions : has
    users ||--o{ buyer_profiles : owns
    users ||--o{ conversation_history : participates
    users ||--o{ comparison_history : performs
    users ||--o{ audit_logs : generates

    buyer_profiles ||--o{ recommendations : drives
    cars ||--o{ car_variants : has
    cars ||--o{ reviews : receives
    cars ||--o{ ownership_cost : has
    cars ||--o{ recommendations : referenced_in

    user_sessions ||--o{ conversation_history : contains

    users {
        uuid id PK
        string email UK
        string password_hash
        string full_name
        string city
        string state
        string role
        timestamp created_at
        timestamp updated_at
    }

    cars {
        uuid id PK
        string brand
        string model
        string body_type
        string fuel
        string transmission
        int safety_rating
        numeric base_price
        numeric mileage
        jsonb features
        jsonb dimensions
        timestamp created_at
    }

    car_variants {
        uuid id PK
        uuid car_id FK
        string name
        numeric price
        string tier
        jsonb feature_diff
    }

    reviews {
        uuid id PK
        uuid car_id FK
        int rating
        text body
        string source
        timestamp review_date
    }

    ownership_cost {
        uuid id PK
        uuid car_id FK
        uuid variant_id FK
        numeric fuel_cost
        numeric insurance
        numeric maintenance
        numeric service
        numeric depreciation
        numeric five_year_total
        int annual_running_km
    }

    buyer_profiles {
        uuid id PK
        uuid user_id FK
        jsonb traits
        jsonb preferences
        timestamp created_at
        timestamp updated_at
    }

    recommendations {
        uuid id PK
        uuid buyer_profile_id FK
        uuid car_id FK
        int match_score
        jsonb reasons
        jsonb pros
        jsonb cons
        numeric expected_ownership_cost
        timestamp created_at
    }

    conversation_history {
        uuid id PK
        uuid session_id FK
        uuid user_id FK
        string role
        text message
        string intent
        timestamp created_at
    }

    comparison_history {
        uuid id PK
        uuid user_id FK
        jsonb car_ids
        text verdict
        timestamp created_at
    }

    user_sessions {
        uuid id PK
        uuid user_id FK
        string refresh_token_hash
        timestamp expires_at
        timestamp created_at
    }

    audit_logs {
        uuid id PK
        uuid user_id FK
        string action
        jsonb metadata
        timestamp created_at
    }
```

---

## Table Reference

| Table | Purpose |
|---|---|
| `users` | Registered accounts, credentials, location, role |
| `cars` | Master car catalog with specs and features |
| `car_variants` | Variants per car (budget / value / luxury) with feature diffs |
| `reviews` | Raw user/expert reviews used for summarization & RAG |
| `ownership_cost` | Computed 5-year cost components per car/variant |
| `buyer_profiles` | Generated buyer persona traits & derived preferences |
| `recommendations` | Stored recommendation results with scores & reasoning |
| `conversation_history` | Full chat transcript per session for memory & analytics |
| `comparison_history` | Saved comparisons and verdicts |
| `user_sessions` | Active sessions / refresh-token management |
| `audit_logs` | Security & action audit trail |

---

## Notes

- **Primary keys** are UUIDs; **foreign keys** enforce referential integrity.
- `jsonb` columns store flexible structures (features, traits, reasons) and are indexable.
- Vector embeddings for cars and reviews are stored in **Qdrant** (not PostgreSQL),
  keyed by the corresponding `cars.id` / `reviews.id`.
- Time columns use `timestamptz`; standard `created_at` / `updated_at` auditing applies.
- Recommended indexes: `cars(brand, body_type, fuel)`, `cars(base_price)`,
  `reviews(car_id)`, `conversation_history(session_id)`, `recommendations(buyer_profile_id)`.
