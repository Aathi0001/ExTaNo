
from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy import func, case

from app.models.expense import Transaction, RecurringTransaction, Category, Account, PaymentMethod


def get_expense_overview(db: Session, user_id: int, month: int, year: int):
    start_date = date(year, month, 1)
    end_date = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)

    totals = db.query(
        func.coalesce(func.sum(case((Transaction.transaction_type == "income", Transaction.amount), else_=0)), 0).label("total_income"),
        func.coalesce(func.sum(case((Transaction.transaction_type == "expense", Transaction.amount), else_=0)), 0).label("total_spent")
    ).filter(Transaction.user_id == user_id, Transaction.status == "completed", Transaction.transaction_date >= start_date, Transaction.transaction_date < end_date).first()

    total_income = float(totals.total_income)
    total_spent = float(totals.total_spent)
    net_savings = total_income - total_spent
    savings_rate = (net_savings / total_income * 100) if total_income > 0 else 0

    recent_rows = db.query(
        Transaction,
        Category.name.label("category_name"),
        Category.icon.label("category_icon"),
        Category.background_color.label("category_color"),
        Account.name.label("account_name"),
        PaymentMethod.name.label("payment_method_name")
    ).outerjoin(Category, Transaction.category_id == Category.id).join(Account, Transaction.account_id == Account.id).outerjoin(PaymentMethod, Transaction.payment_method_id == PaymentMethod.id).filter(
        Transaction.user_id == user_id,
        Transaction.transaction_date >= start_date,
        Transaction.transaction_date < end_date
    ).order_by(Transaction.transaction_date.desc(), Transaction.id.desc()).limit(6).all()

    recent_transactions = [
        {
            "id": transaction.id,
            "title": transaction.title,
            "transaction_type": transaction.transaction_type,
            "amount": transaction.amount,
            "category_name": category_name,
            "category_icon": category_icon,
            "category_color": category_color,
            "account_name": account_name,
            "payment_method_name": payment_method_name,
            "transaction_date": transaction.transaction_date.date() if hasattr(transaction.transaction_date, "date") else transaction.transaction_date,
            "status": transaction.status
        }
        for transaction, category_name, category_icon, category_color, account_name, payment_method_name in recent_rows
    ]

    recurring_rows = db.query(
        RecurringTransaction,
        Category.name.label("category_name"),
        Category.icon.label("category_icon"),
        Category.background_color.label("category_color"),
        Account.name.label("account_name"),
        PaymentMethod.name.label("payment_method_name")
    ).outerjoin(Category, RecurringTransaction.category_id == Category.id).join(Account, RecurringTransaction.account_id == Account.id).outerjoin(PaymentMethod, RecurringTransaction.payment_method_id == PaymentMethod.id).filter(
        RecurringTransaction.user_id == user_id,
        RecurringTransaction.is_active == True,
        RecurringTransaction.next_due_date >= start_date,
        RecurringTransaction.next_due_date < end_date
    ).order_by(RecurringTransaction.next_due_date.asc()).all()

    recurring_transactions = [
        {
            "id": recurring.id,
            "title": recurring.title,
            "transaction_type": recurring.transaction_type,
            "amount": recurring.amount,
            "category_name": category_name,
            "category_icon": category_icon,
            "category_color": category_color,
            "account_name": account_name,
            "payment_method_name": payment_method_name,
            "frequency": recurring.frequency,
            "next_due_date": recurring.next_due_date
        }
        for recurring, category_name, category_icon, category_color, account_name, payment_method_name in recurring_rows
    ]

    return {
        "month": month,
        "year": year,
        "total_income": total_income,
        "total_spent": total_spent,
        "net_savings": net_savings,
        "savings_rate": round(savings_rate, 2),
        "recent_transactions": recent_transactions,
        "recurring_transactions": recurring_transactions
    }
