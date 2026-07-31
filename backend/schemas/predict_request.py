from pydantic import BaseModel, Field


class PredictRequest(BaseModel):

    company: str = Field(
        ...,
        description="Company ticker symbol (e.g. AAPL, MSFT, TSLA)"
    )

    forecast_period: str = Field(
        default="3 Years",
        description="Forecast horizon (e.g. 1 Year, 3 Years, 5 Years)"
    )