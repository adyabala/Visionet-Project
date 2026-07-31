from agents.data_collection_agent import DataCollectionAgent
from agents.forecasting_agent import ForecastAgent
from agents.health_agent import HealthAgent
from agents.risk_agent import RiskAgent
from agents.recommendation_agent import RecommendationAgent
from agents.summary_agent import SummaryAgent


class Executor:

    

    def __init__(self):

        self.agent_map = {

            "collect_data": DataCollectionAgent(),
            "forecast": ForecastAgent(),
            "health": HealthAgent(),
            "risk": RiskAgent(),
            "recommendation": RecommendationAgent(),
            "summary": SummaryAgent()
        }

    def execute(self, plan, context):

        for step in plan.steps:

            if step.name not in self.agent_map:
                print(f"Skipping {step.name} (Not implemented)")
                continue

            print(f"Executing {step.name}")

            agent = self.agent_map[step.name]

            context = agent.run(context)

        return context