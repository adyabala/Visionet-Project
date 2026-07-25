from pydantic import BaseModel
from typing import List


class RiskResult(BaseModel):

    overall_risk: str

    risk_score: float

    reasons: List[str]