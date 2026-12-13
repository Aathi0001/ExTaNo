
from sqlalchemy.orm import Session
from app.models.expense import RecurringTransaction, Account, Category, PaymentMethod


def _recurring_transaction_data(db: Session, user_id: int, recurring_transaction_id: int | None = None):
    query = db.query(RecurringTransaction, Category.name.label("category_name"), Category.icon.label("category_icon"), Category.background_color.label("category_color"), Account.name.label("account_name"), PaymentMethod.name.label("payment_method_name")).outerjoin(Category, RecurringTransaction.category_id == Category.id).join(Account, RecurringTransaction.account_id == Account.id).outerjoin(PaymentMethod, RecurringTransaction.payment_method_id == PaymentMethod.id).filter(RecurringTransaction.user_id == user_id)
    if recurring_transaction_id is not None: query = query.filter(RecurringTransaction.id == recurring_transaction_id)
    rows = query.order_by(RecurringTransaction.next_due_date).all()
    return [{**{column.name: getattr(transaction, column.name) for column in RecurringTransaction.__table__.columns}, "category_name": category_name, "category_icon": category_icon, "category_color": category_color, "account_name": account_name, "payment_method_name": payment_method_name} for transaction, category_name, category_icon, category_color, account_name, payment_method_name in rows]


def get_recurring_transactions(db: Session, user_id: int):
    return _recurring_transaction_data(db, user_id)


def get_recurring_transaction(db: Session, user_id: int, recurring_transaction_id: int):
    results = _recurring_transaction_data(db, user_id, recurring_transaction_id)
    return results[0] if results else None


def _validate_recurring_references(db: Session, user_id: int, account_id: int, category_id: int | None, payment_method_id: int | None):
    if not db.query(Account).filter(Account.id == account_id, Account.user_id == user_id, Account.is_active == True).first(): raise ValueError("Selected account not found or inactive")
    if category_id is not None and not db.query(Category).filter(Category.id == category_id, Category.user_id == user_id, Category.is_active == True).first(): raise ValueError("Selected category not found or inactive")
    if payment_method_id is not None and not db.query(PaymentMethod).filter(PaymentMethod.id == payment_method_id, PaymentMethod.user_id == user_id, PaymentMethod.is_active == True).first(): raise ValueError("Selected payment method not found or inactive")


def _validate_recurring_dates(start_date, end_date, next_due_date):
    if end_date is not None and end_date < start_date: raise ValueError("End date cannot be earlier than start date")
    if next_due_date < start_date: raise ValueError("Next due date cannot be earlier than start date")
    if end_date is not None and next_due_date > end_date: raise ValueError("Next due date cannot be later than end date")


def create_recurring_transaction(db: Session, user_id: int, data):
    _validate_recurring_references(db, user_id, data.account_id, data.category_id, data.payment_method_id)
    _validate_recurring_dates(data.start_date, data.end_date, data.next_due_date)
    transaction = RecurringTransaction(user_id=user_id, **data.model_dump())
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return get_recurring_transaction(db, user_id, transaction.id)


def update_recurring_transaction(db: Session, transaction: RecurringTransaction, data):
    values = data.model_dump(exclude_unset=True)
    if not values: return None
    for field in ("title", "transaction_type", "amount", "account_id", "frequency", "start_date", "next_due_date"):
        if field in values and values[field] is None: raise ValueError(f"{field} cannot be empty")
    account_id = values.get("account_id", transaction.account_id)
    category_id = values.get("category_id", transaction.category_id)
    payment_method_id = values.get("payment_method_id", transaction.payment_method_id)
    start_date = values.get("start_date", transaction.start_date)
    end_date = values.get("end_date", transaction.end_date)
    next_due_date = values.get("next_due_date", transaction.next_due_date)
    _validate_recurring_references(db, transaction.user_id, account_id, category_id, payment_method_id)
    _validate_recurring_dates(start_date, end_date, next_due_date)
    for key, value in values.items(): setattr(transaction, key, value.strip() if key == "title" and value is not None else value)
    db.commit()
    db.refresh(transaction)
    return get_recurring_transaction(db, transaction.user_id, transaction.id)


def update_recurring_transaction_status(db: Session, transaction: RecurringTransaction, is_active: bool):
    transaction.is_active = is_active
    db.commit()
    db.refresh(transaction)
    return get_recurring_transaction(db, transaction.user_id, transaction.id)
