from datetime import datetime, timezone, timedelta
from decimal import Decimal

from sqlalchemy import select, func, case, or_
from sqlalchemy.orm import Session

from app.models.expense import Account, Category, Transaction, Transfer
from app.models.task import Task
from app.models.notes import Note
from app.schemas.dashboard import DashboardResponse, MonthlySummary, RecentExpense, RecentTask, TodayTask, UpcomingTask, RecentNote, AccountSummary, ExpenseChartItem


def get_dashboard(user_id: int, db: Session) -> DashboardResponse:
    now = datetime.now(timezone.utc)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    next_month = (month_start.replace(day=28) + timedelta(days=4)).replace(day=1)
    previous_month_start = (month_start - timedelta(days=1)).replace(day=1)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow_start = today_start + timedelta(days=1)

    def transaction_total(transaction_type, start, end):
        return db.scalar(select(func.coalesce(func.sum(Transaction.amount), Decimal("0.00"))).where(Transaction.user_id == user_id, Transaction.transaction_type == transaction_type, Transaction.status == "completed", Transaction.transaction_date >= start, Transaction.transaction_date < end))

    total_income = transaction_total("income", month_start, next_month)
    total_expenses = transaction_total("expense", month_start, next_month)
    previous_expenses = transaction_total("expense", previous_month_start, month_start)
    expense_change = ((total_expenses - previous_expenses) / previous_expenses * 100) if previous_expenses else Decimal("0.00")

    monthly_summary = MonthlySummary(total_income=total_income, total_expenses=total_expenses, net_balance=total_income - total_expenses, previous_month_expenses=previous_expenses, expense_change_percentage=round(expense_change, 2))

    # Recent expenses
    recent_rows = db.execute(select(Transaction, Category.name, Category.icon, Account.name).outerjoin(Category, (Category.id == Transaction.category_id) & (Category.user_id == user_id)).join(Account, (Account.id == Transaction.account_id) & (Account.user_id == user_id)).where(Transaction.user_id == user_id, Transaction.transaction_type == "expense").order_by(Transaction.transaction_date.desc()).limit(5)).all()

    recent_expenses = [RecentExpense(id=transaction.id, title=transaction.title, transaction_type=transaction.transaction_type, amount=transaction.amount, category_name=category_name, category_icon=category_icon, account_name=account_name, transaction_date=transaction.transaction_date, status=transaction.status) for transaction, category_name, category_icon, account_name in recent_rows]

    # Task queries
    def task_query():
        return select(Task).where(Task.user_id == user_id, Task.is_deleted.is_(False), Task.is_archived.is_(False))

    def format_recent_tasks(tasks):
        return [RecentTask(id=task.id, title=task.title, status=task.status, priority=task.priority, due_at=task.due_at, is_flagged=task.is_flagged) for task in tasks]

    def format_due_tasks(tasks, schema):
        return [schema(id=task.id, title=task.title, status=task.status, priority=task.priority, due_at=task.due_at, is_flagged=task.is_flagged) for task in tasks]

    recent_tasks = db.scalars(task_query().order_by(Task.created_at.desc()).limit(5)).all()
    today_tasks = db.scalars(task_query().where(Task.due_at >= today_start, Task.due_at < tomorrow_start, Task.status != "completed").order_by(Task.due_at.asc())).all()
    upcoming_tasks = db.scalars(task_query().where(Task.due_at >= tomorrow_start, Task.status != "completed").order_by(Task.due_at.asc()).limit(5)).all()

    # Account summary
    total_accounts = db.scalar(select(func.count(Account.id)).where(Account.user_id == user_id, Account.is_active.is_(True))) or 0

    account_conditions = (Account.user_id == user_id, Account.is_active.is_(True), Account.account_type != "credit_card")

    initial_balance = db.scalar(select(func.coalesce(func.sum(Account.initial_amount), Decimal("0.00"))).where(*account_conditions))

    transaction_balance = db.scalar(select(func.coalesce(func.sum(case((Transaction.transaction_type == "income", Transaction.amount), (Transaction.transaction_type == "expense", -Transaction.amount), else_=Decimal("0.00"))), Decimal("0.00"))).join(Account, Account.id == Transaction.account_id).where(Transaction.user_id == user_id, Transaction.status == "completed", *account_conditions))

    transfer_balance = db.scalar(select(func.coalesce(func.sum(case((Transfer.to_account_id == Account.id, Transfer.amount), else_=-Transfer.amount)), Decimal("0.00"))).join(Account, or_(Transfer.from_account_id == Account.id, Transfer.to_account_id == Account.id)).where(Transfer.user_id == user_id, Transfer.status == "completed", *account_conditions))

    account_summary = AccountSummary(total_accounts=total_accounts, total_balance=initial_balance + transaction_balance + transfer_balance)

    # Recent notes
    notes = db.scalars(select(Note).where(Note.user_id == user_id, Note.is_deleted.is_(False), Note.is_archived.is_(False), Note.is_locked.is_(False)).order_by(Note.updated_at.desc()).limit(3)).all()
    recent_notes = [RecentNote(id=note.id, title=note.title, note_type=note.note_type, color=note.color, updated_at=note.updated_at) for note in notes]

    # Expense chart
    chart_rows = db.execute(select(Transaction.category_id, Category.name, Category.icon, Category.background_color, func.sum(Transaction.amount)).outerjoin(Category, (Category.id == Transaction.category_id) & (Category.user_id == user_id)).where(Transaction.user_id == user_id, Transaction.transaction_type == "expense", Transaction.status == "completed", Transaction.transaction_date >= month_start, Transaction.transaction_date < next_month).group_by(Transaction.category_id, Category.name, Category.icon, Category.background_color).order_by(func.sum(Transaction.amount).desc())).all()

    expense_chart = [ExpenseChartItem(category_id=category_id, category_name=category_name or "Uncategorized", category_icon=category_icon, background_color=background_color, total_amount=amount) for category_id, category_name, category_icon, background_color, amount in chart_rows]

    return DashboardResponse(monthly_summary=monthly_summary, recent_expenses=recent_expenses, recent_tasks=format_recent_tasks(recent_tasks), today_tasks=format_due_tasks(today_tasks, TodayTask), upcoming_tasks=format_due_tasks(upcoming_tasks, UpcomingTask), account_summary=account_summary, recent_notes=recent_notes, expense_chart=expense_chart)

