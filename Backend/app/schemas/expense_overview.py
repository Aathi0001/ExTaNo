
from datetime import date
from pydantic import BaseModel


class OverviewTransactionResponse(BaseModel):
    id: int
    title: str
    transaction_type: str
    amount: float
    category_name: str | None
    category_icon: str | None
    category_color: str | None
    account_name: str
    payment_method_name: str | None
    transaction_date: date
    status: str


class OverviewRecurringResponse(BaseModel):
    id: int
    title: str
    transaction_type: str
    amount: float
    category_name: str | None
    category_icon: str | None
    category_color: str | None
    account_name: str
    payment_method_name: str | None
    frequency: str
    next_due_date: date


class ExpenseOverviewResponse(BaseModel):
    month: int
    year: int
    total_income: float
    total_spent: float
    net_savings: float
    savings_rate: float
    recent_transactions: list[OverviewTransactionResponse]
    recurring_transactions: list[OverviewRecurringResponse]
