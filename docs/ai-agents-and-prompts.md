# CarCompass AI — AI Agents & Prompt Engineering

**Version:** 1.0
**Orchestration:** LangGraph + LangChain · **Models:** OpenAI GPT-5.5 / Gemini 2.5 Pro · **Vector DB:** Qdrant

---

## 1. Agent Catalog

| Agent | Responsibility | Key Inputs | Output |
|---|---|---|---|
| **Buyer Understanding Agent** | Dynamically interview the user and extract requirements | User messages | Structured requirement slots |
| **Conversation Memory Agent** | Maintain & retrieve conversation context | Session history | Memory context for downstream agents |
| **Recommendation Agent** | Apply weighted scoring to rank Top 3–5 cars | Persona, candidate cars, reviews | Ranked recommendations |
| **Review Analysis Agent** | Summarize reviews into sentiment & complaints | Retrieved reviews | Positive / negative / complaints / sentiment |
| **Comparison Agent** | Compare cars across dimensions and give a verdict | Car specs & costs | Comparison table + verdict |
| **Ownership Cost Agent** | Estimate 5-year ownership cost | Car, variant, running km | Cost breakdown |
| **Variant Advisor Agent** | Recommend best-value / luxury / budget variants | Variants & feature diffs | Variant guidance |
| **Explanation Agent** | Produce explainable reasoning | Recommendation context | Why this / why not / why variant |

---

## 2. Agent Flow

```mermaid
flowchart LR
    BUA[Buyer Understanding] --> CMA[Conversation Memory]
    CMA --> RA[Recommendation]
    RA --> RAA[Review Analysis]
    RA --> OCA[Ownership Cost]
    RA --> CA[Comparison]
    RA --> VAA[Variant Advisor]
    RA --> EA[Explanation]
    EA --> OUT[Response + Stored Conversation]
```

---

## 3. Prompt Library

The platform uses seven core prompt templates (stored under `prompts/`).

### 3.1 System Prompt
Defines the assistant's role, tone, guardrails, and the business rules it must
always honor (budget ceiling, city availability, safety weighting).

> *"You are CarCompass, an expert and unbiased car buying advisor. Never recommend a
> car above the user's stated budget or unavailable in their city. Always explain your
> reasoning. Ground review claims in retrieved sources."*

### 3.2 Conversation Prompt
Drives the dynamic interview — asks one focused question at a time, avoids
overwhelming the user, and confirms captured requirements.

### 3.3 Recommendation Prompt
Instructs the model to apply the weighted scoring algorithm and return structured
output (match score, reasons, pros, cons, suitable/unsuitable for, alternatives).

### 3.4 Comparison Prompt
Compares cars across price, mileage, safety, features, dimensions, performance,
maintenance, resale, and ownership cost, then issues a clear verdict.

### 3.5 Review Prompt
Summarizes retrieved reviews into positive, negative, common complaints, and an
overall sentiment score — strictly grounded in provided review text (RAG).

### 3.6 Ownership Prompt
Computes/explains the 5-year ownership cost components and total.

### 3.7 Report Prompt
Assembles the downloadable report: buyer profile, recommendation, comparison,
ownership cost, and full reasoning.

---

## 4. Recommendation Scoring

The Recommendation Agent applies **weighted scoring** across these dimensions:

| Dimension | Influenced By |
|---|---|
| Budget Match | User budget (hard constraint — never exceeded) |
| Safety | Safety rating; poor safety → lower rank |
| Mileage | Mileage importance |
| Ownership Cost | 5-year cost estimate |
| Maintenance | Service & maintenance estimates |
| Resale | Resale value data |
| Review Sentiment | Aggregated review analysis |
| Feature Match | Desired features vs. available |
| Brand Preference | Stated brand preference |
| Driving Pattern | Usage pattern & annual running |
| Future Plans | Family plans → vehicle size |

> **Business rules enforced in prompts & post-processing:** budget never exceeded,
> city-unavailable cars filtered out, charging availability gates EV recommendations,
> annual running biases fuel-type recommendation.

---

## 5. RAG & Retrieval

- **Structured search** (PostgreSQL) applies hard filters first (budget, city, fuel).
- **Vector search** (Qdrant) retrieves semantically relevant cars and review chunks.
- Retrieved reviews are passed as grounding context to the Review Analysis and
  Recommendation agents to prevent hallucinated claims.

---

## 6. Observability for AI

- **AI Logs** capture prompt, model, latency, token usage, and retrieved context.
- Conversation turns are persisted to `conversation_history` for memory and analytics.
- Target AI response latency: **< 5 seconds**.
