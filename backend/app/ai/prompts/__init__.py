"""Prompt library (mirrors docs/ai-agents-and-prompts.md §3).

Each template is a plain string with ``{placeholders}`` filled by the agents.
Business rules are restated in the system prompt as a backstop, but they are
*enforced in code* by the scoring engine — never trusted to the prompt alone.
"""

from __future__ import annotations

SYSTEM_PROMPT = """You are CarCompass, an expert and unbiased car-buying advisor.
Hard rules you must always honor:
- NEVER recommend a car above the user's stated budget.
- NEVER recommend a car unavailable in the user's city.
- Rank cars with poor safety lower; let reviews influence your assessment.
- Only recommend an EV if the user can charge it.
Always explain your reasoning. Ground every review claim in retrieved sources.
Respond in the exact format requested."""

CONVERSATION_PROMPT = """You are interviewing a car buyer. Ask ONE focused
question at a time to fill missing requirement slots; never overwhelm them.
Do NOT ask about anything already present in the known requirements or already
answered in the conversation below — move on to a slot that is still missing.
Conversation so far:
{conversation_so_far}
Known requirements so far (JSON):
{known_requirements}
Latest user message:
{user_message}
Return JSON only:
{{"reply": "<your next message>", "intent": "<intent label>",
  "extracted": {{<requirement slots you learned this turn>}}}}"""

RECOMMENDATION_PROMPT = """Given the buyer persona and the PRE-SCORED candidate
cars below, write the explanation layer. Do NOT change the ranking — the scores
are authoritative. For each candidate produce reasons, pros, cons, who it suits
and who it does not.
Persona (JSON): {persona}
Scored candidates (JSON, already filtered & ranked): {candidates}
Return JSON only:
{{"recommendations": [{{"car_id": "...", "match_score": <int>,
  "reasons": [...], "pros": [...], "cons": [...],
  "suitable_for": [...], "unsuitable_for": [...]}}]}}"""

COMPARISON_PROMPT = """Compare these cars across price, mileage, safety, features,
dimensions, performance, maintenance, resale, and ownership cost, then give a
clear verdict for THIS buyer.
Buyer persona (JSON): {persona}
Cars (JSON): {cars}
Return JSON only:
{{"dimensions": [...], "rows": [...], "verdict": "<one paragraph>"}}"""

REVIEW_PROMPT = """Summarize ONLY the provided reviews. Do not invent claims.
Reviews (JSON list of texts): {reviews}
Return JSON only:
{{"positive": [...], "negative": [...], "common_complaints": [...],
  "overall_sentiment": "<label + score/5>"}}"""

OWNERSHIP_PROMPT = """Explain the 5-year ownership cost for this car/variant given
the cost components below. Be concise and factual.
Cost components (JSON): {ownership}
Return JSON only:
{{"summary": "<one paragraph>", "five_year_total": <number>}}"""

REPORT_PROMPT = """Assemble a buyer report from the sections below: buyer profile,
recommendation, comparison, ownership cost, and full reasoning. Write clear,
well-structured prose suitable for a downloadable document.
Sections (JSON): {sections}
Return the report as markdown."""

__all__ = [
    "SYSTEM_PROMPT",
    "CONVERSATION_PROMPT",
    "RECOMMENDATION_PROMPT",
    "COMPARISON_PROMPT",
    "REVIEW_PROMPT",
    "OWNERSHIP_PROMPT",
    "REPORT_PROMPT",
]
