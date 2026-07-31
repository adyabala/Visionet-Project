from agents.base_agent import BaseAgent
from schemas.agent_context import AgentContext
from mcp.yahoo_finance_client import YahooFinanceClient
from schemas.financial_data import FinancialData

class DataCollectionAgent(BaseAgent):

    def __init__(self):
        self.client = YahooFinanceClient()

    def run(self, context: AgentContext):

        company = context.request.company

        data = self.client.get_company_data(company)

        context.historical_data = FinancialData(**data)

        return context