
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel


class MonthlySummary(BaseModel):
    total_income: Decimal
    total_expenses: Decimal
    net_balance: Decimal
    previous_month_expenses: Decimal
    expense_change_percentage: Decimal


class RecentExpense(BaseModel):
    id: int
    title: str
    transaction_type: str
    amount: Decimal
    category_name: str | None
    category_icon: str | None
    account_name: str
    transaction_date: datetime
    status: str


class RecentTask(BaseModel):
    id: int
    title: str
    status: str
    priority: str
    due_at: datetime | None
    is_flagged: bool


class RecentNote(BaseModel):
    id: int
    title: str
    note_type: str
    color: str | None
    updated_at: datetime


class TodayTask(BaseModel):
    id: int
    title: str
    status: str
    priority: str
    due_at: datetime
    is_flagged: bool


class UpcomingTask(BaseModel):
    id: int
    title: str
    status: str
    priority: str
    due_at: datetime
    is_flagged: bool


class AccountSummary(BaseModel):
    total_accounts: int
    total_balance: Decimal


class ExpenseChartItem(BaseModel):
    category_id: int | None
    category_name: str
    category_icon: str | None
    background_color: str | None
    total_amount: Decimal


class DashboardResponse(BaseModel):
    monthly_summary: MonthlySummary
    recent_expenses: list[RecentExpense]
    recent_tasks: list[RecentTask]
    today_tasks: list[TodayTask]
    upcoming_tasks: list[UpcomingTask]
    account_summary: AccountSummary
    recent_notes: list[RecentNote]
    expense_chart: list[ExpenseChartItem]

