"""The 8 CarCompass agents (docs/ai-agents-and-prompts.md §1).

Flow: Buyer Understanding → Conversation Memory → Recommendation, with the
Recommendation Agent fanning out to Review Analysis, Ownership Cost, Comparison,
Variant Advisor, and Explanation.
"""

from app.ai.agents.analysis import (
    ComparisonAgent,
    OwnershipCostAgent,
    ReviewAnalysisAgent,
    VariantAdvisorAgent,
)
from app.ai.agents.base import AgentContext
from app.ai.agents.conversation import (
    BuyerUnderstandingAgent,
    ConversationMemoryAgent,
)
from app.ai.agents.recommendation import ExplanationAgent, RecommendationAgent

__all__ = [
    "AgentContext",
    "BuyerUnderstandingAgent",
    "ConversationMemoryAgent",
    "RecommendationAgent",
    "ExplanationAgent",
    "ReviewAnalysisAgent",
    "OwnershipCostAgent",
    "ComparisonAgent",
    "VariantAdvisorAgent",
]
