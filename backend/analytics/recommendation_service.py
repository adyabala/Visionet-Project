from llm.groq_client import generate_json


class RecommendationService:

    def recommend(self, forecast, health, risk):

        prompt = f"""
You are a professional financial analyst.

Forecast:
Revenue Forecast:
{forecast.revenue}

Net Profit Forecast:
{forecast.net_profit}

Cash Flow Forecast:
{forecast.cash_flow}

Forecast Confidence:
{forecast.confidence}

Health Metrics:
Health Score: {health.health_score}
Grade: {health.grade}
Current Ratio: {health.current_ratio}
Debt to Equity: {health.debt_to_equity}
ROE: {health.roe}
ROA: {health.roa}
Profit Margin: {health.profit_margin}

Risk Assessment:
Overall Risk: {risk.overall_risk}
Risk Score: {risk.risk_score}
Reasons:
{risk.reasons}

Return ONLY valid JSON in this format:

{{
    "recommendation": "Buy/Hold/Sell",
    "confidence": 0-100,
    "reasoning": [
        "...",
        "...",
        "..."
    ]
}}
"""

        return generate_json(prompt)