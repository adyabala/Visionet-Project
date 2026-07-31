class RiskAnalyzer:

    def analyze(self, historical_data, forecast, health):

        reasons = []

        score = 0

        if health.health_score >= 80:
            reasons.append("Strong financial health")
        else:
            score += 20
            reasons.append("Weak financial health")

        if forecast.confidence >= 0.8:
            reasons.append("Reliable forecast")
        else:
            score += 20
            reasons.append("Low forecast confidence")

        if health.debt_to_equity > 1:
            score += 30
            reasons.append("High debt-to-equity ratio")

        if health.profit_margin < 0.10:
            score += 30
            reasons.append("Low profit margin")

        if score <= 20:
            overall = "Low"

        elif score <= 50:
            overall = "Medium"

        else:
            overall = "High"

        return {
            "overall_risk": overall,
            "risk_score": score,
            "reasons": reasons
        }