
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from app.models.expense import Budget, BudgetCategory, Category
from app.schemas.budget_limit_ex import BudgetCreate, BudgetUpdate


def _validate_budget_dates(start_date, end_date):
    if end_date < start_date:
        raise ValueError("End date must be after or equal to start date")


def _validate_categories(db: Session, user_id: int, categories, amount: Decimal):
    category_ids = [item.category_id for item in categories]

    if len(category_ids) != len(set(category_ids)):
        raise ValueError("Duplicate categories are not allowed")

    if sum((item.allocated_amount for item in categories), Decimal("0")) > amount:
        raise ValueError("Category allocations cannot exceed the budget amount")

    if category_ids:
        valid_ids = db.query(Category.id).filter(
            Category.id.in_(category_ids),
            Category.user_id == user_id,
            Category.is_active == True
        ).all()

        if len(valid_ids) != len(category_ids):
            raise ValueError("One or more categories are invalid or inactive")


def _budget_data(db: Session, budget: Budget):
    categories = db.query(BudgetCategory, Category).join(
        Category, BudgetCategory.category_id == Category.id
    ).filter(
        BudgetCategory.budget_id == budget.id,
        BudgetCategory.user_id == budget.user_id,
        Category.user_id == budget.user_id
    ).all()

    return {
        "id": budget.id,
        "name": budget.name,
        "amount": budget.amount,
        "period_type": budget.period_type,
        "start_date": budget.start_date,
        "end_date": budget.end_date,
        "description": budget.description,
        "is_active": budget.is_active,
        "created_at": budget.created_at,
        "updated_at": budget.updated_at,
        "categories": [
            {
                "id": budget_category.id,
                "category_id": budget_category.category_id,
                "category_name": category.name,
                "icon": category.icon,
                "color": category.background_color,
                "allocated_amount": budget_category.allocated_amount
            }
            for budget_category, category in categories
        ]
    }

def get_budgets(db: Session, user_id: int):
    budgets = db.query(Budget).filter(
        Budget.user_id == user_id
    ).order_by(Budget.created_at.desc()).all()

    return {
        "total_count": len(budgets),
        "budgets": [_budget_data(db, budget) for budget in budgets]
    }


def get_budget(db: Session, user_id: int, budget_id: int):
    budget = db.query(Budget).filter(
        Budget.id == budget_id,
        Budget.user_id == user_id
    ).first()

    return _budget_data(db, budget) if budget else None


def create_budget(db: Session, user_id: int, data: BudgetCreate):
    _validate_budget_dates(data.start_date, data.end_date)
    _validate_categories(db, user_id, data.categories, data.amount)

    try:
        budget = Budget(
            user_id=user_id,
            name=data.name,
            amount=data.amount,
            period_type=data.period_type,
            start_date=data.start_date,
            end_date=data.end_date,
            description=data.description,
            is_active=True
        )

        db.add(budget)
        db.flush()

        for item in data.categories:
            db.add(BudgetCategory(
                user_id=user_id,
                budget_id=budget.id,
                category_id=item.category_id,
                allocated_amount=item.allocated_amount
            ))

        db.commit()
        db.refresh(budget)
        return _budget_data(db, budget)

    except Exception:
        db.rollback()
        raise


def update_budget(db: Session, budget: Budget, data: BudgetUpdate):
    update_data = data.model_dump(exclude_unset=True)
    if not update_data:
        return None

    categories = update_data.pop("categories", None)
    amount = update_data.get("amount", budget.amount)
    start_date = update_data.get("start_date", budget.start_date)
    end_date = update_data.get("end_date", budget.end_date)

    _validate_budget_dates(start_date, end_date)

    if categories is not None:
        _validate_categories(db, budget.user_id, categories, amount)
    else:
        existing_categories = db.query(BudgetCategory).filter(
            BudgetCategory.budget_id == budget.id,
            BudgetCategory.user_id == budget.user_id
        ).all()

        if sum((item.allocated_amount for item in existing_categories), Decimal("0")) > amount:
            raise ValueError("Budget amount cannot be less than the total category allocations")

    try:
        for field, value in update_data.items():
            setattr(budget, field, value)

        if categories is not None:
            db.query(BudgetCategory).filter(
                BudgetCategory.budget_id == budget.id,
                BudgetCategory.user_id == budget.user_id
            ).delete(synchronize_session=False)

            for item in categories:
                db.add(BudgetCategory(
                    user_id=budget.user_id,
                    budget_id=budget.id,
                    category_id=item.category_id,
                    allocated_amount=item.allocated_amount
                ))

        budget.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(budget)
        return _budget_data(db, budget)

    except Exception:
        db.rollback()
        raise


def update_budget_status(db: Session, budget: Budget, is_active: bool):
    if budget.is_active != is_active:
        budget.is_active = is_active
        budget.updated_at = datetime.now(timezone.utc)

    try:
        db.commit()
        db.refresh(budget)
        return _budget_data(db, budget)

    except Exception:
        db.rollback()
        raise

