from agents.base_agent import BaseAgent

from analytics.risk_service import RiskService

from schemas.agent_context import AgentContext
from schemas.risk_result import RiskResult


class RiskAgent(BaseAgent):

    def __init__(self):
        self.service = RiskService()

    def run(self, context: AgentContext):

        result = self.service.analyze(
            context.historical_data,
            context.forecast,
            context.health
        )

        context.risk = RiskResult(**result)
        print("Risk Agent Completed")
        return context