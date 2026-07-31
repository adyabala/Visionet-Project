from analytics.linear_regression import LinearRegressionForecast


class ForecastingService:

    def __init__(self):

        self.model = LinearRegressionForecast()

    def forecast(self, historical_data):

        return self.model.forecast(
            historical_data
        )