from orchestrator.planner import Planner
from orchestrator.executor import Executor
from schemas.agent_context import AgentContext

class Orchestrator:

    def __init__(self):

        self.planner = Planner()

        self.executor = Executor()

    def run(self, request):

        context = AgentContext(
            request=request
        )

        plan = self.planner.create_plan(request)

        

        result = self.executor.execute(plan, context)
        print("========== Pipeline Completed ==========")
        print("Company:", result.request.company)

        print("Historical Data:", result.historical_data is not None)
        print("Forecast:", result.forecast is not None)
        print("Health:", result.health is not None)
        print("Risk:", result.risk is not None)
        return result