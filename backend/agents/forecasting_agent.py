from agents.base_agent import BaseAgent

from analytics.forecasting_service import ForecastingService

from schemas.agent_context import AgentContext
from schemas.forecast_result import ForecastResult


class ForecastAgent(BaseAgent):

    def __init__(self):

        self.service = ForecastingService()

    def run(self, context: AgentContext):

        result = self.service.forecast(
            context.historical_data
        )

        context.forecast = ForecastResult(
            **result
        )

        return context