from llm.groq_client import generate_json


class SummaryService:

    def summarize(
        self,
        company,
        forecast,
        health,
        risk,
        recommendation
    ):

        prompt = f"""
You are a senior equity research analyst at a global investment firm.

Your task is to write an executive financial summary for investors.

Company:
{company}

Forecast
--------
Revenue Forecast:
{forecast.revenue}

Net Profit Forecast:
{forecast.net_profit}

Cash Flow Forecast:
{forecast.cash_flow}

Forecast Confidence:
{forecast.confidence:.2f}

Financial Health
----------------
Health Score: {health.health_score}/100
Grade: {health.grade}
Current Ratio: {health.current_ratio}
Debt to Equity: {health.debt_to_equity}
ROE: {health.roe}
ROA: {health.roa}
Profit Margin: {health.profit_margin}

Risk Assessment
---------------
Overall Risk: {risk.overall_risk}
Risk Score: {risk.risk_score}

Risk Reasons:
{chr(10).join("- " + r for r in risk.reasons)}

Investment Recommendation
-------------------------
Recommendation:
{recommendation.recommendation}

Confidence:
{recommendation.confidence}%

Reasons:
{chr(10).join("- " + r for r in recommendation.reasoning)}

Instructions:

Write a professional executive summary.

Requirements:
- 120-180 words.
- Write in formal financial language.
- Mention revenue outlook.
- Mention profitability outlook.
- Mention financial health.
- Mention risk level.
- Mention the investment recommendation.
- Explain WHY the recommendation was given.
- Do NOT use bullet points.
- Do NOT repeat the raw data.
- Do NOT invent facts.
- Make it read like an equity research report.

Return ONLY valid JSON.

{{
    "summary":"..."
}}
"""

        return generate_json(prompt)