from pydantic import BaseModel
from typing import Optional
from schemas.financial_data import FinancialData
from schemas.forecast_result import ForecastResult
from schemas.health_result import HealthResult
from schemas.predict_request import PredictRequest
from schemas.risk_result import RiskResult
from schemas.recommendation_result import RecommendationResult
from schemas.summary_result import SummaryResult


class AgentContext(BaseModel):

    request: PredictRequest

    historical_data: FinancialData | None = None

    forecast: ForecastResult | None = None

    health: HealthResult | None = None

    risk: RiskResult | None = None

    recommendation: RecommendationResult | None = None

    summary: SummaryResult | None = None