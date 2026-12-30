from sqlalchemy.orm import Session

from app.models.expense import PaymentMethod, Account


# PAYMENT METHOD DATA

def _payment_method_data(db: Session, user_id: int, payment_method_id: int | None = None):
    query = db.query(
        PaymentMethod,
        Account.name.label("account_name")
    ).outerjoin(
        Account,
        PaymentMethod.account_id == Account.id
    ).filter(
        PaymentMethod.user_id == user_id
    )

    if payment_method_id is not None:
        query = query.filter(PaymentMethod.id == payment_method_id)

    rows = query.order_by(PaymentMethod.name).all()

    return [
        {
            **{column.name: getattr(method, column.name) for column in PaymentMethod.__table__.columns},
            "account_name": account_name
        }
        for method, account_name in rows
    ]


def get_payment_methods(db: Session, user_id: int):
    payment_methods = _payment_method_data(db, user_id)

    accounts = db.query(
        Account.id,
        Account.name,
        Account.account_type
    ).filter(
        Account.user_id == user_id,
        Account.is_active.is_(True)
    ).order_by(
        Account.name
    ).all()

    return {
        "payment_methods": payment_methods,
        "accounts": [
            {
                "id": account.id,
                "name": account.name,
                "account_type": account.account_type
            }
            for account in accounts
        ]
    }


def get_payment_method(db: Session, user_id: int, payment_method_id: int):
    results = _payment_method_data(db, user_id, payment_method_id)
    return results[0] if results else None


# VALIDATION

def _validate_account(db: Session, user_id: int, account_id: int | None):
    if account_id is None:
        return

    account = db.query(Account).filter(
        Account.id == account_id,
        Account.user_id == user_id,
        Account.is_active.is_(True)
    ).first()

    if not account:
        raise ValueError("Selected account not found or inactive")


# CREATE

def create_payment_method(db: Session, user_id: int, data):
    _validate_account(db, user_id, data.account_id)

    payment_method = PaymentMethod(
        user_id=user_id,
        name=data.name,
        method_type=data.method_type,
        account_id=data.account_id,
        description=data.description
    )

    try:
        db.add(payment_method)
        db.commit()
        db.refresh(payment_method)
    except Exception:
        db.rollback()
        raise

    return get_payment_method(db, user_id, payment_method.id)


# UPDATE

def update_payment_method(db: Session, payment_method: PaymentMethod, data):
    values = data.model_dump(exclude_unset=True)

    if not values:
        return None

    if "account_id" in values:
        _validate_account(db, payment_method.user_id, values["account_id"])

    for key, value in values.items():
        setattr(payment_method, key, value)

    try:
        db.commit()
        db.refresh(payment_method)
    except Exception:
        db.rollback()
        raise

    return get_payment_method(db, payment_method.user_id, payment_method.id)


# STATUS

def update_payment_method_status(db: Session, payment_method: PaymentMethod, is_active: bool):
    payment_method.is_active = is_active

    try:
        db.commit()
        db.refresh(payment_method)
    except Exception:
        db.rollback()
        raise

    return get_payment_method(db, payment_method.user_id, payment_method.id)


# DELETE

def delete_payment_method(db: Session, payment_method: PaymentMethod):
    try:
        db.delete(payment_method)
        db.commit()
    except Exception:
        db.rollback()
        raise
