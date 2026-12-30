import calendar
from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy.orm import Session

from app.models.expense import RecurringTransaction, Transaction, Account, Category, PaymentMethod, ColorPalette
from app.utils.enums import ColorType, TransactionType


# RECURRING TRANSACTION DATA

def _recurring_transaction_data(db: Session, user_id: int, recurring_transaction_id: int | None = None):
    query = db.query(
        RecurringTransaction,
        Category.name.label("category_name"),
        Category.icon.label("category_icon"),
        ColorPalette.id.label("color_id"),
        ColorPalette.name.label("color_name"),
        ColorPalette.hex_code.label("color_hex_code"),
        Account.name.label("account_name"),
        PaymentMethod.name.label("payment_method_name")
    ).outerjoin(
        Category, RecurringTransaction.category_id == Category.id
    ).outerjoin(
        ColorPalette, (Category.color_id == ColorPalette.id) & (ColorPalette.color_type == ColorType.CATEGORY.value)
    ).join(
        Account, RecurringTransaction.account_id == Account.id
    ).outerjoin(
        PaymentMethod, RecurringTransaction.payment_method_id == PaymentMethod.id
    ).filter(
        RecurringTransaction.user_id == user_id
    )

    if recurring_transaction_id is not None:
        query = query.filter(RecurringTransaction.id == recurring_transaction_id)

    rows = query.order_by(RecurringTransaction.next_due_date.asc()).all()

    def format_row(row):
        recurring, category_name, category_icon, color_id, color_name, color_hex_code, account_name, payment_method_name = row

        return {
            "id": recurring.id,
            "title": recurring.title,
            "transaction_type": recurring.transaction_type,
            "amount": recurring.amount,
            "category_id": recurring.category_id,
            "category_name": category_name,
            "category_icon": category_icon,
            "category_color": {
                "id": color_id,
                "name": color_name,
                "hex_code": color_hex_code
            } if color_id is not None else None,
            "account_id": recurring.account_id,
            "account_name": account_name,
            "payment_method_id": recurring.payment_method_id,
            "payment_method_name": payment_method_name,
            "frequency": recurring.frequency,
            "start_date": recurring.start_date,
            "end_date": recurring.end_date,
            "next_due_date": recurring.next_due_date,
            "last_generated_date": recurring.last_generated_date,
            "description": recurring.description,
            "is_active": recurring.is_active,
            "created_at": recurring.created_at,
            "updated_at": recurring.updated_at
        }

    if recurring_transaction_id is not None:
        return format_row(rows[0]) if rows else None

    return [format_row(row) for row in rows]


# VALIDATION

def _validate_recurring_references(db: Session, user_id: int, account_id: int, category_id: int | None, payment_method_id: int | None, transaction_type: str):
    account = db.query(Account.id).filter(
        Account.id == account_id,
        Account.user_id == user_id,
        Account.is_active.is_(True)
    ).first()

    if not account:
        raise ValueError("Invalid or inactive account")

    if category_id is not None:
        category = db.query(Category).filter(
            Category.id == category_id,
            Category.user_id == user_id,
            Category.is_active.is_(True)
        ).first()

        if not category:
            raise ValueError("Invalid or inactive category")

        if category.category_type != transaction_type:
            raise ValueError("Category type must match transaction type")

    if payment_method_id is not None:
        payment_method = db.query(PaymentMethod.id).filter(
            PaymentMethod.id == payment_method_id,
            PaymentMethod.user_id == user_id,
            PaymentMethod.is_active.is_(True)
        ).first()

        if not payment_method:
            raise ValueError("Invalid or inactive payment method")


# GET RECURRING TRANSACTIONS

def get_recurring_transactions(db: Session, user_id: int):
    return _recurring_transaction_data(db, user_id)


def get_recurring_transaction(db: Session, user_id: int, recurring_transaction_id: int):
    return _recurring_transaction_data(db, user_id, recurring_transaction_id)


# CREATE RECURRING TRANSACTION

def create_recurring_transaction(db: Session, user_id: int, data):
    transaction_type = data.transaction_type.value
    frequency = data.frequency.value

    _validate_recurring_references(
        db, user_id, data.account_id, data.category_id,
        data.payment_method_id, transaction_type
    )

    recurring = RecurringTransaction(
        user_id=user_id,
        title=data.title,
        transaction_type=transaction_type,
        amount=data.amount,
        category_id=data.category_id,
        account_id=data.account_id,
        payment_method_id=data.payment_method_id,
        frequency=frequency,
        start_date=data.start_date,
        end_date=data.end_date,
        next_due_date=data.next_due_date,
        description=data.description
    )

    try:
        db.add(recurring)
        db.commit()
        db.refresh(recurring)
        return get_recurring_transaction(db, user_id, recurring.id)
    except Exception:
        db.rollback()
        raise


# UPDATE RECURRING TRANSACTION

def update_recurring_transaction(db: Session, recurring: RecurringTransaction, data):
    updates = data.model_dump(exclude_unset=True)

    if not updates:
        return None

    transaction_type = updates.get("transaction_type", recurring.transaction_type)
    frequency = updates.get("frequency", recurring.frequency)

    if hasattr(transaction_type, "value"):
        transaction_type = transaction_type.value

    if hasattr(frequency, "value"):
        frequency = frequency.value

    account_id = updates.get("account_id", recurring.account_id)
    category_id = updates.get("category_id", recurring.category_id)
    payment_method_id = updates.get("payment_method_id", recurring.payment_method_id)

    _validate_recurring_references(
        db, recurring.user_id, account_id, category_id,
        payment_method_id, transaction_type
    )

    final_start_date = updates.get("start_date", recurring.start_date)
    final_end_date = updates.get("end_date", recurring.end_date)
    final_next_due_date = updates.get("next_due_date", recurring.next_due_date)

    if final_end_date and final_end_date < final_start_date:
        raise ValueError("End date cannot be before start date")
    if final_next_due_date < final_start_date:
        raise ValueError("Next due date cannot be before start date")
    if final_end_date and final_next_due_date > final_end_date:
        raise ValueError("Next due date cannot be after end date")

    try:
        for field, value in updates.items():
            if hasattr(value, "value"):
                value = value.value
            setattr(recurring, field, value)

        db.commit()
        db.refresh(recurring)
        return get_recurring_transaction(db, recurring.user_id, recurring.id)
    except Exception:
        db.rollback()
        raise


# UPDATE STATUS

def update_recurring_transaction_status(db: Session, recurring: RecurringTransaction, is_active: bool):
    recurring.is_active = is_active

    try:
        db.commit()
        db.refresh(recurring)
        return get_recurring_transaction(db, recurring.user_id, recurring.id)
    except Exception:
        db.rollback()
        raise


# DELETE RECURRING TRANSACTION

def delete_recurring_transaction(db: Session, recurring: RecurringTransaction):
    try:
        db.delete(recurring)
        db.commit()
        return True
    except Exception:
        db.rollback()
        raise
