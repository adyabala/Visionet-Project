from typing import Dict

from pydantic import BaseModel


class ForecastResult(BaseModel):

    revenue: Dict[str, float]

    expenses: Dict[str, float]

    net_profit: Dict[str, float]

    cash_flow: Dict[str, float]

    confidence: float