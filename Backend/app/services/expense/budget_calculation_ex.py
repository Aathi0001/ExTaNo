
import calendar
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.expense import Budget, BudgetCategory, Transaction


# DATE HELPERS

def _add_months(value: date, months: int):
    month_index = value.month - 1 + months
    year = value.year + month_index // 12
    month = month_index % 12 + 1
    day = min(value.day, calendar.monthrange(year, month)[1])

    return date(year, month, day)


def _get_next_period_dates(budget: Budget, previous_end: date):
    start_date = previous_end + timedelta(days=1)

    if budget.period_type == "weekly":
        end_date = start_date + timedelta(days=6)

    elif budget.period_type == "monthly":
        end_date = _add_months(start_date, 1) - timedelta(days=1)

    elif budget.period_type == "quarterly":
        end_date = _add_months(start_date, 3) - timedelta(days=1)

    elif budget.period_type == "yearly":
        end_date = _add_months(start_date, 12) - timedelta(days=1)

    elif budget.period_type == "custom":
        duration = (budget.end_date - budget.start_date).days
        end_date = start_date + timedelta(days=duration)

    else:
        raise ValueError(f"Unsupported budget period type: {budget.period_type}")

    return start_date, end_date


# BUDGET CALCULATIONS

def _compute_spent_by_category(db: Session, user_id: int, start_date: date, end_date: date):
    start_datetime = datetime.combine(start_date, time.min, tzinfo=timezone.utc)
    end_datetime = datetime.combine(end_date + timedelta(days=1), time.min, tzinfo=timezone.utc)

    results = db.query(
        Transaction.category_id,
        func.coalesce(func.sum(Transaction.amount), 0).label("spent_amount")
    ).filter(
        Transaction.user_id == user_id,
        Transaction.transaction_type == "expense",
        Transaction.status == "completed",
        Transaction.transaction_date >= start_datetime,
        Transaction.transaction_date < end_datetime
    ).group_by(
        Transaction.category_id
    ).all()

    spent_by_category = {
        category_id: Decimal(str(spent_amount))
        for category_id, spent_amount in results
        if category_id is not None
    }

    total_spent = sum(
        (Decimal(str(spent_amount)) for _, spent_amount in results),
        Decimal("0.00")
    )

    return total_spent, spent_by_category


def recalculate_budget_snapshot(db: Session, user_id: int, budget: Budget):
    if budget.user_id != user_id:
        raise ValueError("Budget not found")

    total_spent, spent_by_category = _compute_spent_by_category(
        db,
        user_id,
        budget.start_date,
        budget.end_date
    )

    budget.spent_amount = total_spent
    budget.remaining_amount = budget.amount - total_spent

    allocations = db.query(BudgetCategory).filter(
        BudgetCategory.budget_id == budget.id
    ).all()

    for allocation in allocations:
        allocation.spent_amount = spent_by_category.get(
            allocation.category_id,
            Decimal("0.00")
        )

    db.flush()

    return budget


# BUDGET CLOSING

def _close_budget(db: Session, user_id: int, budget: Budget):
    if budget.is_closed:
        return

    recalculate_budget_snapshot(db, user_id, budget)

    budget.is_closed = True
    budget.closed_at = datetime.now(timezone.utc)


def _create_next_budget_period(db: Session, root: Budget, previous_period: Budget):
    start_date, end_date = _get_next_period_dates(
        root,
        previous_period.end_date
    )

    next_budget = Budget(
        user_id=root.user_id,
        parent_budget_id=root.id,
        name=root.name,
        amount=root.amount,
        period_type=root.period_type,
        start_date=start_date,
        end_date=end_date,
        repeat=False,
        spent_amount=None,
        remaining_amount=None,
        is_closed=False,
        closed_at=None,
        description=root.description,
        is_active=root.is_active
    )

    db.add(next_budget)
    db.flush()

    allocations = db.query(BudgetCategory).filter(
        BudgetCategory.budget_id == root.id
    ).all()

    for allocation in allocations:
        db.add(BudgetCategory(
            budget_id=next_budget.id,
            category_id=allocation.category_id,
            allocated_amount=allocation.allocated_amount,
            spent_amount=None
        ))

    db.flush()

    return next_budget


def sync_ended_budgets(db: Session, user_id: int):
    today = date.today()

    try:
        ended_budgets = db.query(Budget).filter(
            Budget.user_id == user_id,
            Budget.is_closed.is_(False),
            Budget.end_date < today
        ).all()

        for budget in ended_budgets:
            _close_budget(db, user_id, budget)

        recurring_roots = db.query(Budget).filter(
		    Budget.user_id == user_id,
		    Budget.parent_budget_id.is_(None),
		    Budget.repeat.is_(True),
		    Budget.is_active.is_(True)
		).all()

        for root in recurring_roots:
            latest_period = db.query(Budget).filter(
                (Budget.id == root.id) |
                (Budget.parent_budget_id == root.id)
            ).order_by(
                Budget.end_date.desc(),
                Budget.id.desc()
            ).first()

            while latest_period and latest_period.end_date < today:
                next_period = _create_next_budget_period(
                    db,
                    root,
                    latest_period
                )

                if next_period.end_date < today:
                    _close_budget(db, user_id, next_period)

                latest_period = next_period

        db.commit()

    except Exception:
        db.rollback()
        raise


# HISTORICAL TRANSACTION CHANGES
def recalculate_closed_budgets_for_dates(db: Session, user_id: int, dates):
    affected_dates = {
        value.date() if isinstance(value, datetime) else value
        for value in dates
        if value is not None
    }

    if not affected_dates:
        return

    budget_ids = set()

    for transaction_date in affected_dates:
        matching_budgets = db.query(Budget.id).filter(
            Budget.user_id == user_id,
            Budget.is_closed.is_(True),
            Budget.start_date <= transaction_date,
            Budget.end_date >= transaction_date
        ).all()

        budget_ids.update(row.id for row in matching_budgets)

    if not budget_ids:
        return

    budgets = db.query(Budget).filter(
        Budget.user_id == user_id,
        Budget.id.in_(budget_ids)
    ).all()

    for budget in budgets:
        recalculate_budget_snapshot(db, user_id, budget)

    db.flush()