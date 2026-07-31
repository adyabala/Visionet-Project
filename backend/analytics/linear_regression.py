from sklearn.linear_model import LinearRegression
import numpy as np

from analytics.utils import extract_metric


class LinearRegressionForecast:

    def forecast_metric(self, statement, metric_name):

        years, values = extract_metric(statement, metric_name)

        print(metric_name)
        print(years)
        print(values)
        
        if len(values) < 2:
            return {}, 0.0

        X = np.arange(len(values)).reshape(-1, 1)

        y = np.array(values)

        model = LinearRegression()

        model.fit(X, y)

        future = np.arange(
            len(values),
            len(values) + 3
        ).reshape(-1, 1)

        prediction = model.predict(future)

        confidence = model.score(X, y)

        next_year = int(years[-1]) + 1

        forecast = {}

        for value in prediction:

            forecast[str(next_year)] = float(value)

            next_year += 1

        return forecast, float(confidence)

    def forecast(self, historical_data):

        revenue, revenue_score = self.forecast_metric(
            historical_data.income_statement,
            "Total Revenue"
        )

        profit, profit_score = self.forecast_metric(
            historical_data.income_statement,
            "Net Income"
        )

        cashflow, cash_score = self.forecast_metric(
            historical_data.cash_flow,
            "Operating Cash Flow"
        )

        return {

            "revenue": revenue,

            "expenses": {},

            "net_profit": profit,

            "cash_flow": cashflow,

            "confidence": (
                revenue_score +
                profit_score +
                cash_score
            ) / 3
        }