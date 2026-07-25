from analytics.risk_analyzer import RiskAnalyzer


class RiskService:

    def __init__(self):
        self.analyzer = RiskAnalyzer()

    def analyze(self, historical_data, forecast, health):

        return self.analyzer.analyze(
            historical_data,
            forecast,
            health
        )