
from sqlalchemy.orm import Session
from app.models.expense import PaymentMethod, Account


def _payment_method_data(db: Session, user_id: int, payment_method_id: int | None = None):
    query = db.query(PaymentMethod, Account.name.label("account_name")).outerjoin(Account, PaymentMethod.account_id == Account.id).filter(PaymentMethod.user_id == user_id)
    if payment_method_id is not None: query = query.filter(PaymentMethod.id == payment_method_id)
    rows = query.order_by(PaymentMethod.name).all()
    return [{**{column.name: getattr(method, column.name) for column in PaymentMethod.__table__.columns}, "account_name": account_name} for method, account_name in rows]


def get_payment_methods(db: Session, user_id: int):
    return _payment_method_data(db, user_id)


def get_payment_method(db: Session, user_id: int, payment_method_id: int):
    results = _payment_method_data(db, user_id, payment_method_id)
    return results[0] if results else None


def _validate_account(db: Session, user_id: int, account_id: int | None):
    if account_id is not None and not db.query(Account).filter(Account.id == account_id, Account.user_id == user_id, Account.is_active == True).first():
        raise ValueError("Selected account not found or inactive")


def create_payment_method(db: Session, user_id: int, data):
    _validate_account(db, user_id, data.account_id)
    payment_method = PaymentMethod(user_id=user_id, name=data.name.strip(), method_type=data.method_type, account_id=data.account_id, description=data.description)
    db.add(payment_method)
    db.commit()
    db.refresh(payment_method)
    return get_payment_method(db, user_id, payment_method.id)


def update_payment_method(db: Session, payment_method: PaymentMethod, data):
    values = data.model_dump(exclude_unset=True)
    if not values: return None
    if "account_id" in values: _validate_account(db, payment_method.user_id, values["account_id"])
    if "name" in values and values["name"] is not None: values["name"] = values["name"].strip()
    for key, value in values.items(): setattr(payment_method, key, value)
    db.commit()
    db.refresh(payment_method)
    return get_payment_method(db, payment_method.user_id, payment_method.id)


def update_payment_method_status(db: Session, payment_method: PaymentMethod, is_active: bool):
    payment_method.is_active = is_active
    db.commit()
    db.refresh(payment_method)
    return get_payment_method(db, payment_method.user_id, payment_method.id)
