from agents.base_agent import BaseAgent

from analytics.summary_service import SummaryService

from schemas.agent_context import AgentContext
from schemas.summary_result import SummaryResult


class SummaryAgent(BaseAgent):

    def __init__(self):
        self.service = SummaryService()

    def run(self, context: AgentContext):

        print("Executing Summary Agent")

        result = self.service.summarize(
            context.request.company,
            context.forecast,
            context.health,
            context.risk,
            context.recommendation
        )

        context.summary = SummaryResult(**result)

        print("Summary Agent Completed")

        return context