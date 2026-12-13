
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func, case

from app.models.expense import (
    Transaction,
    Category,
    Account,
    PaymentMethod,
    ExpenseTag,
    ExpenseTagMapping
)


def get_transaction_summary(db: Session, user_id: int, month: int, year: int):
    start_date = datetime(year, month, 1)
    end_date = datetime(year + 1, 1, 1) if month == 12 else datetime(year, month + 1, 1)

    totals = db.query(
        func.coalesce(func.sum(case((Transaction.transaction_type == "income", Transaction.amount), else_=0)), 0).label("total_received"),
        func.coalesce(func.sum(case((Transaction.transaction_type == "expense", Transaction.amount), else_=0)), 0).label("total_spent")
    ).filter(
        Transaction.user_id == user_id,
        Transaction.status == "completed",
        Transaction.transaction_date >= start_date,
        Transaction.transaction_date < end_date
    ).first()

    total_received = float(totals.total_received)
    total_spent = float(totals.total_spent)

    return {
        "month": month,
        "year": year,
        "total_received": total_received,
        "total_spent": total_spent,
        "net_balance": total_received - total_spent
    }


def get_transactions(db: Session, user_id: int, month: int, year: int, skip: int, limit: int):
    start_date = datetime(year, month, 1)
    end_date = datetime(year + 1, 1, 1) if month == 12 else datetime(year, month + 1, 1)

    rows = db.query(
        Transaction,
        Category.name.label("category_name"),
        Category.icon.label("category_icon"),
        Category.background_color.label("category_color"),
        Account.name.label("account_name"),
        PaymentMethod.name.label("payment_method_name")
    ).outerjoin(
        Category, Transaction.category_id == Category.id
    ).join(
        Account, Transaction.account_id == Account.id
    ).outerjoin(
        PaymentMethod, Transaction.payment_method_id == PaymentMethod.id
    ).filter(
        Transaction.user_id == user_id,
        Transaction.transaction_date >= start_date,
        Transaction.transaction_date < end_date
    ).order_by(
        Transaction.transaction_date.desc(),
        Transaction.id.desc()
    ).offset(skip).limit(limit + 1).all()

    has_more = len(rows) > limit
    rows = rows[:limit]

    items = [
        {
            "id": transaction.id,
            "title": transaction.title,
            "transaction_type": transaction.transaction_type,
            "amount": float(transaction.amount),
            "category_name": category_name,
            "category_icon": category_icon,
            "category_color": category_color,
            "account_name": account_name,
            "payment_method_name": payment_method_name,
            "transaction_date": transaction.transaction_date,
            "description": transaction.description,
            "reference_number": transaction.reference_number,
            "status": transaction.status
        }
        for transaction, category_name, category_icon, category_color, account_name, payment_method_name in rows
    ]

    return {
        "month": month,
        "year": year,
        "items": items,
        "has_more": has_more,
        "next_skip": skip + len(items) if has_more else None
    }


def _get_transaction_response(db: Session, user_id: int, transaction_id: int):
    row = db.query(
        Transaction,
        Category.name.label("category_name"),
        Category.icon.label("category_icon"),
        Category.background_color.label("category_color"),
        Account.name.label("account_name"),
        PaymentMethod.name.label("payment_method_name")
    ).outerjoin(
        Category, Transaction.category_id == Category.id
    ).join(
        Account, Transaction.account_id == Account.id
    ).outerjoin(
        PaymentMethod, Transaction.payment_method_id == PaymentMethod.id
    ).filter(
        Transaction.id == transaction_id,
        Transaction.user_id == user_id
    ).first()

    if not row:
        return None

    transaction, category_name, category_icon, category_color, account_name, payment_method_name = row

    return {
        "id": transaction.id,
        "title": transaction.title,
        "transaction_type": transaction.transaction_type,
        "amount": float(transaction.amount),
        "category_name": category_name,
        "category_icon": category_icon,
        "category_color": category_color,
        "account_name": account_name,
        "payment_method_name": payment_method_name,
        "transaction_date": transaction.transaction_date,
        "description": transaction.description,
        "reference_number": transaction.reference_number,
        "status": transaction.status
    }


def _validate_transaction_references(db: Session, user_id: int, transaction_type: str, account_id: int, category_id: int | None, payment_method_id: int | None):
    if transaction_type not in ["income", "expense"]:
        raise ValueError("Invalid transaction type")

    account = db.query(Account).filter(
        Account.id == account_id,
        Account.user_id == user_id,
        Account.is_active == True
    ).first()

    if not account:
        raise ValueError("Selected account is invalid or inactive")

    if category_id is not None:
        category = db.query(Category).filter(
            Category.id == category_id,
            Category.user_id == user_id,
            Category.is_active == True
        ).first()

        if not category:
            raise ValueError("Selected category is invalid or inactive")

        if category.category_type != transaction_type:
            raise ValueError("Category type does not match transaction type")

    if payment_method_id is not None:
        payment_method = db.query(PaymentMethod).filter(
            PaymentMethod.id == payment_method_id,
            PaymentMethod.user_id == user_id,
            PaymentMethod.is_active == True
        ).first()

        if not payment_method:
            raise ValueError("Selected payment method is invalid or inactive")

        if payment_method.account_id is not None and payment_method.account_id != account_id:
            raise ValueError("Payment method does not belong to the selected account")


def _validate_transaction_tags(db: Session, user_id: int, tag_ids: list[int]):
    tag_ids = list(set(tag_ids))

    if tag_ids:
        valid_tags = db.query(ExpenseTag.id).filter(
            ExpenseTag.id.in_(tag_ids),
            ExpenseTag.user_id == user_id
        ).all()

        if len(valid_tags) != len(tag_ids):
            raise ValueError("One or more selected tags are invalid")

    return tag_ids


def create_transaction(db: Session, user_id: int, data):
    if data.status not in ["completed", "pending", "cancelled"]:
        raise ValueError("Invalid transaction status")

    _validate_transaction_references(
        db,
        user_id,
        data.transaction_type,
        data.account_id,
        data.category_id,
        data.payment_method_id
    )

    tag_ids = _validate_transaction_tags(db, user_id, data.tag_ids)

    try:
        transaction = Transaction(
            user_id=user_id,
            title=data.title,
            transaction_type=data.transaction_type,
            amount=data.amount,
            category_id=data.category_id,
            account_id=data.account_id,
            payment_method_id=data.payment_method_id,
            transaction_date=data.transaction_date,
            description=data.description,
            reference_number=data.reference_number,
            status=data.status
        )

        db.add(transaction)
        db.flush()

        for tag_id in tag_ids:
            db.add(ExpenseTagMapping(
                user_id=user_id,
                transaction_id=transaction.id,
                tag_id=tag_id
            ))

        db.commit()

        return _get_transaction_response(db, user_id, transaction.id)

    except Exception:
        db.rollback()
        raise


def update_transaction(db: Session, user_id: int, transaction_id: int, data):
    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id,
        Transaction.user_id == user_id
    ).first()

    if not transaction:
        raise ValueError("Transaction not found")

    update_data = data.dict(exclude_unset=True)
    tag_ids = update_data.pop("tag_ids", None)

    new_type = update_data.get("transaction_type", transaction.transaction_type)
    new_account_id = update_data.get("account_id", transaction.account_id)
    new_category_id = update_data.get("category_id", transaction.category_id)
    new_payment_method_id = update_data.get("payment_method_id", transaction.payment_method_id)
    new_status = update_data.get("status", transaction.status)

    if new_status not in ["completed", "pending", "cancelled"]:
        raise ValueError("Invalid transaction status")

    _validate_transaction_references(
        db,
        user_id,
        new_type,
        new_account_id,
        new_category_id,
        new_payment_method_id
    )

    if tag_ids is not None:
        tag_ids = _validate_transaction_tags(db, user_id, tag_ids)

    try:
        for field, value in update_data.items():
            setattr(transaction, field, value)

        if tag_ids is not None:
            db.query(ExpenseTagMapping).filter(
                ExpenseTagMapping.transaction_id == transaction_id,
                ExpenseTagMapping.user_id == user_id
            ).delete(synchronize_session=False)

            for tag_id in tag_ids:
                db.add(ExpenseTagMapping(
                    user_id=user_id,
                    transaction_id=transaction_id,
                    tag_id=tag_id
                ))

        db.commit()

        return _get_transaction_response(db, user_id, transaction_id)

    except Exception:
        db.rollback()
        raise


def delete_transaction(db: Session, user_id: int, transaction_id: int):
    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id,
        Transaction.user_id == user_id
    ).first()

    if not transaction:
        raise ValueError("Transaction not found")

    try:
        db.query(ExpenseTagMapping).filter(
            ExpenseTagMapping.transaction_id == transaction_id,
            ExpenseTagMapping.user_id == user_id
        ).delete(synchronize_session=False)

        db.delete(transaction)
        db.commit()

    except Exception:
        db.rollback()
        raise
