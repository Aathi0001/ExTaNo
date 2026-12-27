from datetime import datetime
from sqlalchemy.orm import Session, aliased
from sqlalchemy import func, case, or_

from app.models.expense import (
    Transaction,
    Transfer,
    Category,
    Account,
    PaymentMethod,
    ExpenseTag,
    ExpenseTagMapping
)


def _get_tags_map(db: Session, user_id: int, transaction_ids: list[int]) -> dict[int, list[dict]]:
    if not transaction_ids:
        return {}

    rows = (
        db.query(ExpenseTagMapping.transaction_id, ExpenseTag.id, ExpenseTag.name, ExpenseTag.color)
        .join(ExpenseTag, ExpenseTagMapping.tag_id == ExpenseTag.id)
        .filter(
            ExpenseTagMapping.user_id == user_id,
            ExpenseTagMapping.transaction_id.in_(transaction_ids)
        )
        .all()
    )

    tags_map: dict[int, list[dict]] = {}
    for tx_id, tag_id, name, color in rows:
        tags_map.setdefault(tx_id, []).append({
            "id": tag_id,
            "name": name,
            "color": color
        })
    return tags_map


def _transfer_to_item(transfer: Transfer, from_name: str, from_type: str, to_name: str) -> dict:
    return {
        "id": transfer.id,
        "title": f"{from_name} → {to_name}",
        "transaction_type": "transfer",
        "amount": float(transfer.amount),
        "category_id": None,
        "category_name": "Transfer",
        "category_icon": "repeat",
        "category_color": "#48484A",
        "account_id": transfer.from_account_id,
        "account_name": from_name,
        "account_type": from_type,
        "to_account_id": transfer.to_account_id,
        "to_account_name": to_name,
        "payment_method_id": None,
        "payment_method_name": None,
        "recurring_transaction_id": None,
        "tags": [],
        "transaction_date": transfer.transfer_date,
        "description": transfer.description,
        "reference_number": transfer.reference_number,
        "status": transfer.status
    }


def _get_transfer_response(db: Session, user_id: int, transfer_id: int):
    FromAccount = aliased(Account)
    ToAccount = aliased(Account)

    row = (
        db.query(
            Transfer,
            FromAccount.name.label("from_name"),
            FromAccount.account_type.label("from_type"),
            ToAccount.name.label("to_name"),
        )
        .join(FromAccount, Transfer.from_account_id == FromAccount.id)
        .join(ToAccount, Transfer.to_account_id == ToAccount.id)
        .filter(Transfer.id == transfer_id, Transfer.user_id == user_id)
        .first()
    )
    if not row:
        return None
    transfer, from_name, from_type, to_name = row
    return _transfer_to_item(transfer, from_name, from_type, to_name)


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


def get_transactions(
    db: Session,
    user_id: int,
    month: int,
    year: int,
    skip: int,
    limit: int,
    transaction_type: str | None = None,
    account_id: int | None = None,
    account_type: str | None = None,
    category_id: int | None = None,
    payment_method_id: int | None = None,
    tag_id: int | None = None,
    source: str | None = None,
    status: str | None = None,
    search: str | None = None,
):
    start_date = datetime(year, month, 1)
    end_date = datetime(year + 1, 1, 1) if month == 12 else datetime(year, month + 1, 1)

    items: list[dict] = []

    # 1. Regular Income / Expense transactions
    if transaction_type != "transfer":
        query = db.query(
            Transaction,
            Category.name.label("category_name"),
            Category.icon.label("category_icon"),
            Category.background_color.label("category_color"),
            Account.name.label("account_name"),
            Account.account_type.label("account_type"),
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
        )

        if transaction_type in ["income", "expense"]:
            query = query.filter(Transaction.transaction_type == transaction_type)
        if account_id is not None:
            query = query.filter(Transaction.account_id == account_id)
        if account_type:
            query = query.filter(Account.account_type == account_type)
        if category_id is not None:
            query = query.filter(Transaction.category_id == category_id)
        if payment_method_id is not None:
            query = query.filter(Transaction.payment_method_id == payment_method_id)
        if tag_id is not None:
            query = query.join(
                ExpenseTagMapping, Transaction.id == ExpenseTagMapping.transaction_id
            ).filter(
                ExpenseTagMapping.user_id == user_id,
                ExpenseTagMapping.tag_id == tag_id
            )
        if source == "recurring":
            query = query.filter(Transaction.recurring_transaction_id.isnot(None))
        elif source == "one_time":
            query = query.filter(Transaction.recurring_transaction_id.is_(None))
        if status in ["completed", "pending", "cancelled"]:
            query = query.filter(Transaction.status == status)
        if search and search.strip():
            pattern = f"%{search.strip()}%"
            query = query.filter(
                or_(
                    Transaction.title.ilike(pattern),
                    Transaction.description.ilike(pattern),
                    Transaction.reference_number.ilike(pattern)
                )
            )

        rows = query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc()).all()
        tags_map = _get_tags_map(db, user_id, [r[0].id for r in rows])

        for transaction, category_name, category_icon, category_color, account_name, account_type_val, payment_method_name in rows:
            items.append({
                "id": transaction.id,
                "title": transaction.title,
                "transaction_type": transaction.transaction_type,
                "amount": float(transaction.amount),
                "category_id": transaction.category_id,
                "category_name": category_name,
                "category_icon": category_icon,
                "category_color": category_color,
                "account_id": transaction.account_id,
                "account_name": account_name,
                "account_type": account_type_val,
                "to_account_id": None,
                "to_account_name": None,
                "payment_method_id": transaction.payment_method_id,
                "payment_method_name": payment_method_name,
                "recurring_transaction_id": transaction.recurring_transaction_id,
                "tags": tags_map.get(transaction.id, []),
                "transaction_date": transaction.transaction_date,
                "description": transaction.description,
                "reference_number": transaction.reference_number,
                "status": transaction.status
            })

    # 2. Transfers (only when not filtering by tx-only fields)
    include_transfers = (
        transaction_type in (None, "transfer")
        and category_id is None
        and payment_method_id is None
        and tag_id is None
        and source != "recurring"
    )

    if include_transfers:
        FromAccount = aliased(Account)
        ToAccount = aliased(Account)

        t_query = (
            db.query(
                Transfer,
                FromAccount.name.label("from_name"),
                FromAccount.account_type.label("from_type"),
                ToAccount.name.label("to_name"),
            )
            .join(FromAccount, Transfer.from_account_id == FromAccount.id)
            .join(ToAccount, Transfer.to_account_id == ToAccount.id)
            .filter(
                Transfer.user_id == user_id,
                Transfer.transfer_date >= start_date,
                Transfer.transfer_date < end_date
            )
        )

        if account_id is not None:
            t_query = t_query.filter(
                or_(Transfer.from_account_id == account_id, Transfer.to_account_id == account_id)
            )
        if account_type:
            t_query = t_query.filter(
                or_(FromAccount.account_type == account_type, ToAccount.account_type == account_type)
            )
        if status in ["completed", "pending", "cancelled"]:
            t_query = t_query.filter(Transfer.status == status)
        if search and search.strip():
            pattern = f"%{search.strip()}%"
            t_query = t_query.filter(
                or_(
                    FromAccount.name.ilike(pattern),
                    ToAccount.name.ilike(pattern),
                    Transfer.description.ilike(pattern),
                    Transfer.reference_number.ilike(pattern)
                )
            )

        for transfer, from_name, from_type, to_name in t_query.all():
            items.append(_transfer_to_item(transfer, from_name, from_type, to_name))

    # 3. Sort combined list newest first & paginate
    items.sort(key=lambda x: (x["transaction_date"], x["id"]), reverse=True)
    paginated = items[skip:skip + limit + 1]
    has_more = len(paginated) > limit
    paginated = paginated[:limit]

    return {
        "month": month,
        "year": year,
        "items": paginated,
        "has_more": has_more,
        "next_skip": skip + len(paginated) if has_more else None
    }


def _get_transaction_response(db: Session, user_id: int, transaction_id: int):
    row = db.query(
        Transaction,
        Category.name.label("category_name"),
        Category.icon.label("category_icon"),
        Category.background_color.label("category_color"),
        Account.name.label("account_name"),
        Account.account_type.label("account_type"),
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

    transaction, category_name, category_icon, category_color, account_name, account_type_val, payment_method_name = row
    tags_map = _get_tags_map(db, user_id, [transaction.id])

    return {
        "id": transaction.id,
        "title": transaction.title,
        "transaction_type": transaction.transaction_type,
        "amount": float(transaction.amount),
        "category_id": transaction.category_id,
        "category_name": category_name,
        "category_icon": category_icon,
        "category_color": category_color,
        "account_id": transaction.account_id,
        "account_name": account_name,
        "account_type": account_type_val,
        "to_account_id": None,
        "to_account_name": None,
        "payment_method_id": transaction.payment_method_id,
        "payment_method_name": payment_method_name,
        "recurring_transaction_id": transaction.recurring_transaction_id,
        "tags": tags_map.get(transaction.id, []),
        "transaction_date": transaction.transaction_date,
        "description": transaction.description,
        "reference_number": transaction.reference_number,
        "status": transaction.status
    }


def _validate_transfer_accounts(db: Session, user_id: int, from_account_id: int, to_account_id: int | None):
    if to_account_id is None:
        raise ValueError("Destination account is required for transfers")
    if from_account_id == to_account_id:
        raise ValueError("Source and destination accounts must be different")

    from_acc = db.query(Account).filter(Account.id == from_account_id, Account.user_id == user_id, Account.is_active == True).first()
    if not from_acc:
        raise ValueError("Source account is invalid or inactive")

    to_acc = db.query(Account).filter(Account.id == to_account_id, Account.user_id == user_id, Account.is_active == True).first()
    if not to_acc:
        raise ValueError("Destination account is invalid or inactive")


def _validate_transaction_references(
    db: Session,
    user_id: int,
    transaction_type: str,
    account_id: int,
    category_id: int | None,
    payment_method_id: int | None
):
    if transaction_type not in ["income", "expense"]:
        raise ValueError("Invalid transaction type")

    account = db.query(Account).filter(Account.id == account_id, Account.user_id == user_id, Account.is_active == True).first()
    if not account:
        raise ValueError("Selected account is invalid or inactive")

    if category_id is not None:
        category = db.query(Category).filter(Category.id == category_id, Category.user_id == user_id, Category.is_active == True).first()
        if not category:
            raise ValueError("Selected category is invalid or inactive")
        if category.category_type != transaction_type:
            raise ValueError("Category type does not match transaction type")

    if payment_method_id is not None:
        payment_method = db.query(PaymentMethod).filter(PaymentMethod.id == payment_method_id, PaymentMethod.user_id == user_id, PaymentMethod.is_active == True).first()
        if not payment_method:
            raise ValueError("Selected payment method is invalid or inactive")
        if payment_method.account_id is not None and payment_method.account_id != account_id:
            raise ValueError("Payment method does not belong to the selected account")


def _validate_transaction_tags(db: Session, user_id: int, tag_ids: list[int]):
    tag_ids = list(set(tag_ids))
    if tag_ids:
        valid_tags = db.query(ExpenseTag.id).filter(ExpenseTag.id.in_(tag_ids), ExpenseTag.user_id == user_id).all()
        if len(valid_tags) != len(tag_ids):
            raise ValueError("One or more selected tags are invalid")
    return tag_ids


def create_transaction(db: Session, user_id: int, data):
    if data.status not in ["completed", "pending", "cancelled"]:
        raise ValueError("Invalid transaction status")

    if data.transaction_type == "transfer":
        _validate_transfer_accounts(db, user_id, data.account_id, data.to_account_id)
        transfer = Transfer(
            user_id=user_id,
            from_account_id=data.account_id,
            to_account_id=data.to_account_id,
            amount=data.amount,
            transfer_date=data.transaction_date,
            description=data.description,
            reference_number=data.reference_number,
            status=data.status
        )
        db.add(transfer)
        db.commit()
        db.refresh(transfer)
        return _get_transfer_response(db, user_id, transfer.id)

    _validate_transaction_references(db, user_id, data.transaction_type, data.account_id, data.category_id, data.payment_method_id)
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
            db.add(ExpenseTagMapping(user_id=user_id, transaction_id=transaction.id, tag_id=tag_id))

        db.commit()
        return _get_transaction_response(db, user_id, transaction.id)
    except Exception:
        db.rollback()
        raise


def update_transaction(db: Session, user_id: int, transaction_id: int, data):
    if data.transaction_type == "transfer":
        transfer = db.query(Transfer).filter(Transfer.id == transaction_id, Transfer.user_id == user_id).first()
        if not transfer:
            raise ValueError("Transfer not found")

        update_data = data.model_dump(exclude_unset=True)
        new_from = update_data.get("account_id", transfer.from_account_id)
        new_to = update_data.get("to_account_id", transfer.to_account_id)
        new_status = update_data.get("status", transfer.status)

        if new_status not in ["completed", "pending", "cancelled"]:
            raise ValueError("Invalid transaction status")

        _validate_transfer_accounts(db, user_id, new_from, new_to)

        transfer.from_account_id = new_from
        transfer.to_account_id = new_to
        if "amount" in update_data:
            transfer.amount = update_data["amount"]
        if "transaction_date" in update_data:
            transfer.transfer_date = update_data["transaction_date"]
        if "description" in update_data:
            transfer.description = update_data["description"]
        if "reference_number" in update_data:
            transfer.reference_number = update_data["reference_number"]
        transfer.status = new_status

        db.commit()
        return _get_transfer_response(db, user_id, transfer.id)

    transaction = db.query(Transaction).filter(Transaction.id == transaction_id, Transaction.user_id == user_id).first()
    if not transaction:
        raise ValueError("Transaction not found")

    update_data = data.model_dump(exclude_unset=True)
    update_data.pop("to_account_id", None)
    tag_ids = update_data.pop("tag_ids", None)

    new_type = update_data.get("transaction_type", transaction.transaction_type)
    new_account_id = update_data.get("account_id", transaction.account_id)
    new_category_id = update_data.get("category_id", transaction.category_id)
    new_payment_method_id = update_data.get("payment_method_id", transaction.payment_method_id)
    new_status = update_data.get("status", transaction.status)

    if new_status not in ["completed", "pending", "cancelled"]:
        raise ValueError("Invalid transaction status")

    _validate_transaction_references(db, user_id, new_type, new_account_id, new_category_id, new_payment_method_id)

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
                db.add(ExpenseTagMapping(user_id=user_id, transaction_id=transaction_id, tag_id=tag_id))

        db.commit()
        return _get_transaction_response(db, user_id, transaction_id)
    except Exception:
        db.rollback()
        raise


def delete_transaction(db: Session, user_id: int, transaction_id: int, is_transfer: bool = False):
    if is_transfer:
        transfer = db.query(Transfer).filter(Transfer.id == transaction_id, Transfer.user_id == user_id).first()
        if not transfer:
            raise ValueError("Transfer not found")
        db.delete(transfer)
        db.commit()
        return

    transaction = db.query(Transaction).filter(Transaction.id == transaction_id, Transaction.user_id == user_id).first()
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