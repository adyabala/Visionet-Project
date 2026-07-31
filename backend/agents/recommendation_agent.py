from agents.base_agent import BaseAgent

from analytics.recommendation_service import RecommendationService

from schemas.agent_context import AgentContext
from schemas.recommendation_result import RecommendationResult


class RecommendationAgent(BaseAgent):

    def __init__(self):
        self.service = RecommendationService()

    def run(self, context: AgentContext):

        print("Executing Recommendation Agent")

        result = self.service.recommend(
            context.forecast,
            context.health,
            context.risk
        )

        context.recommendation = RecommendationResult(**result)

        print("Recommendation Agent Completed")

        return context