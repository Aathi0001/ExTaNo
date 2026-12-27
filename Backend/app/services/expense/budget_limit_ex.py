
import calendar
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.core import ColorPalette
from app.models.expense import Budget, BudgetCategory, Category
from app.schemas.expense import BudgetCreate, BudgetUpdate
from app.utils.enums import CategoryType
from app.services.expense.budget_calculation_ex import (
    _compute_spent_by_category,
    sync_ended_budgets
)


# BUDGET HELPERS

def _get_budget_counts(budgets):
    counts = {
        "active_count": 0,
        "inactive_count": 0,
        "closed_count": 0
    }

    for budget in budgets:
        if budget.is_closed:
            counts["closed_count"] += 1
        elif budget.is_active:
            counts["active_count"] += 1
        else:
            counts["inactive_count"] += 1

    return counts


def _get_budget_timeline(budgets, year: int):
    timeline = []

    for month in range(1, 13):
        month_start = date(year, month, 1)
        month_end = date(year, month, calendar.monthrange(year, month)[1])

        month_budgets = [
            budget for budget in budgets
            if budget.start_date <= month_end and budget.end_date >= month_start
        ]

        timeline.append({
            "month": month,
            "label": calendar.month_abbr[month],
            "budget_count": len(month_budgets),
            **_get_budget_counts(month_budgets)
        })

    return timeline


def _get_budget_categories(db: Session, budget_id: int, spent_by_category=None):
    results = db.query(BudgetCategory, Category, ColorPalette).join(
        Category, BudgetCategory.category_id == Category.id
    ).outerjoin(
        ColorPalette, Category.color_id == ColorPalette.id
    ).filter(
        BudgetCategory.budget_id == budget_id
    ).order_by(BudgetCategory.id).all()

    categories = []

    for allocation, category, color in results:
        spent_amount = (
            allocation.spent_amount
            if spent_by_category is None
            else spent_by_category.get(category.id, Decimal("0.00"))
        )

        categories.append({
            "id": allocation.id,
            "category_id": allocation.category_id,
            "category": {
                "id": category.id,
                "name": category.name,
                "category_type": category.category_type,
                "icon": category.icon,
                "color_id": category.color_id,
                "color": {
                    "id": color.id,
                    "name": color.name,
                    "hex_code": color.hex_code
                } if color else None,
                "parent_id": category.parent_id,
                "description": category.description,
                "is_active": category.is_active,
                "created_at": category.created_at,
                "updated_at": category.updated_at
            },
            "allocated_amount": allocation.allocated_amount,
            "spent_amount": spent_amount
        })

    return categories


def _get_budget_response(db: Session, budget: Budget):
    if budget.is_closed:
        spent_amount = budget.spent_amount
        remaining_amount = budget.remaining_amount
        spent_by_category = None
    else:
        spent_amount, spent_by_category = _compute_spent_by_category(
            db,
            budget.user_id,
            budget.start_date,
            budget.end_date
        )
        remaining_amount = budget.amount - spent_amount

    return {
        "id": budget.id,
        "parent_budget_id": budget.parent_budget_id,
        "name": budget.name,
        "amount": budget.amount,
        "period_type": budget.period_type,
        "start_date": budget.start_date,
        "end_date": budget.end_date,
        "repeat": budget.repeat,
        "spent_amount": spent_amount,
        "remaining_amount": remaining_amount,
        "is_closed": budget.is_closed,
        "closed_at": budget.closed_at,
        "description": budget.description,
        "is_active": budget.is_active,
        "created_at": budget.created_at,
        "updated_at": budget.updated_at,
        "categories": _get_budget_categories(
            db,
            budget.id,
            spent_by_category
        )
    }


def _validate_dates(start_date: date, end_date: date):
    if start_date is None or end_date is None:
        raise ValueError("Start date and end date are required")

    if end_date < start_date:
        raise ValueError("End date cannot be before start date")

    if (end_date - start_date).days >= 366:
        raise ValueError("Budget period cannot exceed 366 days")


def _validate_parent_budget(
    db: Session,
    user_id: int,
    parent_budget_id: int | None,
    budget_id: int | None = None
):
    if parent_budget_id is None:
        return

    if parent_budget_id == budget_id:
        raise ValueError("A budget cannot be its own parent")

    parent = db.query(Budget).filter(
        Budget.id == parent_budget_id,
        Budget.user_id == user_id
    ).first()

    if not parent:
        raise ValueError("Parent budget not found")

    if parent.parent_budget_id is not None:
        raise ValueError("A child budget cannot be used as a parent")


def _validate_categories(db: Session, user_id: int, categories):
    category_ids = [item.category_id for item in categories]

    if len(category_ids) != len(set(category_ids)):
        raise ValueError("Duplicate categories are not allowed")

    if not category_ids:
        return

    valid_ids = {
        row.id
        for row in db.query(Category.id).filter(
            Category.user_id == user_id,
            Category.id.in_(category_ids),
            Category.category_type == CategoryType.EXPENSE.value
        ).all()
    }

    if len(valid_ids) != len(category_ids):
        raise ValueError("One or more categories are invalid")


# BUDGET CRUD

def get_budgets(
    db: Session,
    user_id: int,
    year: int,
    month: int | None = None
):
    if month is not None and not 1 <= month <= 12:
        raise ValueError("Month must be between 1 and 12")

    sync_ended_budgets(db, user_id)

    year_start = date(year, 1, 1)
    year_end = date(year, 12, 31)

    budgets = db.query(Budget).filter(
        Budget.user_id == user_id,
        Budget.start_date <= year_end,
        Budget.end_date >= year_start
    ).order_by(
        Budget.start_date.desc(),
        Budget.id.desc()
    ).all()

    timeline = _get_budget_timeline(budgets, year)

    if month is not None:
        month_start = date(year, month, 1)
        month_end = date(year, month, calendar.monthrange(year, month)[1])

        filtered_budgets = [
            budget for budget in budgets
            if budget.start_date <= month_end and budget.end_date >= month_start
        ]
    else:
        filtered_budgets = budgets

    return {
        "year": year,
        "selected_month": month,
        "timeline": timeline,
        "budgets": [
            _get_budget_response(db, budget)
            for budget in filtered_budgets
        ],
        **_get_budget_counts(filtered_budgets)
    }


def get_budget(db: Session, user_id: int, budget_id: int):
    sync_ended_budgets(db, user_id)

    budget = db.query(Budget).filter(
        Budget.id == budget_id,
        Budget.user_id == user_id
    ).first()

    if not budget:
        return None

    return _get_budget_response(db, budget)


def create_budget(db: Session, user_id: int, data: BudgetCreate):
    _validate_dates(data.start_date, data.end_date)
    _validate_parent_budget(db, user_id, data.parent_budget_id)
    _validate_categories(db, user_id, data.categories)

    budget_data = data.model_dump(exclude={"categories"})
    budget_data["period_type"] = data.period_type.value

    budget = Budget(user_id=user_id, **budget_data)

    try:
        db.add(budget)
        db.flush()

        for item in data.categories:
            db.add(BudgetCategory(
                budget_id=budget.id,
                category_id=item.category_id,
                allocated_amount=item.allocated_amount
            ))

        db.commit()
        db.refresh(budget)

        return _get_budget_response(db, budget)

    except Exception:
        db.rollback()
        raise


def update_budget(db: Session, budget: Budget, data: BudgetUpdate):
    if budget.is_closed:
        raise ValueError("Closed budgets cannot be edited")

    updates = data.model_dump(exclude_unset=True, exclude={"categories"})
    categories = data.categories

    required_fields = {
        "name",
        "amount",
        "period_type",
        "start_date",
        "end_date",
        "repeat"
    }

    for field in required_fields.intersection(updates):
        if updates[field] is None:
            raise ValueError(f"{field.replace('_', ' ').title()} cannot be empty")

    start_date = updates.get("start_date", budget.start_date)
    end_date = updates.get("end_date", budget.end_date)

    _validate_dates(start_date, end_date)

    if updates.get("period_type") is not None:
        updates["period_type"] = updates["period_type"].value

    if categories is not None:
        _validate_categories(db, budget.user_id, categories)

    try:
        for field, value in updates.items():
            setattr(budget, field, value)

        if categories is not None:
            existing_rows = db.query(BudgetCategory).filter(
                BudgetCategory.budget_id == budget.id
            ).all()

            existing_map = {
                row.category_id: row
                for row in existing_rows
            }

            submitted_ids = {item.category_id for item in categories}

            for category_id, row in existing_map.items():
                if category_id not in submitted_ids:
                    db.delete(row)

            for item in categories:
                existing = existing_map.get(item.category_id)

                if existing:
                    existing.allocated_amount = item.allocated_amount
                else:
                    db.add(BudgetCategory(
                        budget_id=budget.id,
                        category_id=item.category_id,
                        allocated_amount=item.allocated_amount
                    ))

        db.commit()
        db.refresh(budget)

        return _get_budget_response(db, budget)

    except Exception:
        db.rollback()
        raise


def update_budget_status(db: Session, budget: Budget, is_active: bool):
    if budget.is_closed:
        raise ValueError("Closed budgets cannot be activated or deactivated")

    try:
        budget.is_active = is_active
        db.commit()
        db.refresh(budget)

        return _get_budget_response(db, budget)

    except Exception:
        db.rollback()
        raise


def delete_budget(db: Session, budget: Budget):
    try:
        budgets_to_delete = [budget]

        if budget.parent_budget_id is None:
            child_budgets = db.query(Budget).filter(
                Budget.parent_budget_id == budget.id,
                Budget.user_id == budget.user_id
            ).all()

            budgets_to_delete.extend(child_budgets)

        budget_ids = [item.id for item in budgets_to_delete]

        db.query(BudgetCategory).filter(
            BudgetCategory.budget_id.in_(budget_ids)
        ).delete(synchronize_session=False)

        for item in budgets_to_delete:
            db.delete(item)

        db.commit()

    except Exception:
        db.rollback()
        raise
