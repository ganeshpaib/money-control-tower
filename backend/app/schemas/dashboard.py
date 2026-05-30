from pydantic import BaseModel


class CategoryBreakdown(BaseModel):
    category: str
    amount: float
    count: int


class TopPayee(BaseModel):
    description: str
    amount: float
    count: int


class BalancePoint(BaseModel):
    date: str
    balance: float


class DashboardResponse(BaseModel):
    month: str
    total_income: float
    total_expenses: float
    total_investments: float
    net_savings: float
    savings_rate: float
    opening_balance: float
    closing_balance: float
    by_category: list[CategoryBreakdown]
    top_payees: list[TopPayee]
    balance_trend: list[BalancePoint]
