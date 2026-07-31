from pydantic import BaseModel
from typing import Dict, Any


class FinancialData(BaseModel):

    company_info: Dict[str, Any]

    history: Dict[str, Any]

    income_statement: Dict[str, Any]

    balance_sheet: Dict[str, Any]

    cash_flow: Dict[str, Any]

    quarterly_income: Dict[str, Any]

    quarterly_balance_sheet: Dict[str, Any]

    quarterly_cash_flow: Dict[str, Any]

    recommendations: Dict[str, Any]

    calendar: Dict[str, Any]