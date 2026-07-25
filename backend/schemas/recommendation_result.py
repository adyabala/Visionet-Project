from pydantic import BaseModel
from typing import List


class RecommendationResult(BaseModel):

    recommendation: str

    confidence: int

    reasoning: List[str]