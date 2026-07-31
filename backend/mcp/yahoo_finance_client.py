import yfinance as yf


def dataframe_to_dict(df):
    if df is None or df.empty:
        return {}

    data = df.to_dict()

    converted = {}

    for key, value in data.items():
        converted[str(key)] = value

    return converted


class YahooFinanceClient:

    def get_company_data(self, ticker: str):

        ticker = yf.Ticker(ticker)

        return {

            "company_info": dict(ticker.info),

            "history": dataframe_to_dict(
                ticker.history(period="10y")
            ),

            "income_statement": dataframe_to_dict(
                ticker.financials
            ),

            "balance_sheet": dataframe_to_dict(
                ticker.balance_sheet
            ),

            "cash_flow": dataframe_to_dict(
                ticker.cashflow
            ),

            "quarterly_income": dataframe_to_dict(
                ticker.quarterly_financials
            ),

            "quarterly_balance_sheet": dataframe_to_dict(
                ticker.quarterly_balance_sheet
            ),

            "quarterly_cash_flow": dataframe_to_dict(
                ticker.quarterly_cashflow
            ),

            "recommendations": (
                ticker.recommendations.to_dict()
                if ticker.recommendations is not None
                else {}
            ),

            "calendar": (
                dict(ticker.calendar)
                if ticker.calendar is not None
                else {}
            )
        }