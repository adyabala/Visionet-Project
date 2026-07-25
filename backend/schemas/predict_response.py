from pydantic import BaseModel
from typing import Optional

from schemas.forecast_result import ForecastResult
from schemas.health_result import HealthResult
from schemas.risk_result import RiskResult
from schemas.recommendation_result import RecommendationResult
from schemas.summary_result import SummaryResult


class PredictResponse(BaseModel):

    company: str

    forecast: Optional[ForecastResult] = None

    health: Optional[HealthResult] = None

    risk: RiskResult | None = None

    recommendation: RecommendationResult | None = None

    summary: SummaryResult | None = None