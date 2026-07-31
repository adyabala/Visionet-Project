from pydantic import BaseModel

class HealthResult(BaseModel):

    current_ratio: float = 0

    debt_to_equity: float = 0

    roe: float = 0

    roa: float = 0

    profit_margin: float = 0

    health_score: float = 0

    grade: str = "Unknown"