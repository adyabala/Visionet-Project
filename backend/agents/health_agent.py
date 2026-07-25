from agents.base_agent import BaseAgent

from analytics.health_service import HealthService

from schemas.agent_context import AgentContext
from schemas.health_result import HealthResult


class HealthAgent(BaseAgent):

    def __init__(self):
        self.service = HealthService()

    def run(self, context: AgentContext):

        print("Executing Health Agent")

        result = self.service.calculate(
            context.historical_data,
            context.forecast
        )

        context.health = HealthResult(**result)

        print("Health Agent Completed")

        return context