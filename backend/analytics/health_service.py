from analytics.financial_ratios import FinancialRatioCalculator


class HealthService:

    def __init__(self):
        self.calculator = FinancialRatioCalculator()

    def calculate(self, historical_data, forecast):

        return self.calculator.calculate(
            historical_data,
            forecast
        )