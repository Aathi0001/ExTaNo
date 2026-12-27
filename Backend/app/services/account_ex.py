from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.expense import Account
from app.schemas.account_ex import AccountCreate, AccountUpdate

ACCOUNT_TYPES = [
    {"label": "Cash", "value": "cash", "icon": "banknote"},
    {"label": "Bank Account", "value": "bank", "icon": "landmark"},
    {"label": "Credit Card", "value": "credit_card", "icon": "credit-card"},
    {"label": "Debit Card", "value": "debit_card", "icon": "credit-card"},
    {"label": "Wallet", "value": "wallet", "icon": "wallet"},
    {"label": "Investment", "value": "investment", "icon": "trending-up"},
    {"label": "Other", "value": "other", "icon": "circle-dot"},
]

CURRENCIES = [
    {"code": "INR", "symbol": "₹", "label": "INR (₹)"},
    {"code": "USD", "symbol": "$", "label": "USD ($)"},
    {"code": "EUR", "symbol": "€", "label": "EUR (€)"},
    {"code": "GBP", "symbol": "£", "label": "GBP (£)"},
]


def get_accounts(db: Session, user_id: int):
    accounts = db.query(Account).filter(Account.user_id == user_id).order_by(Account.created_at.desc()).all()

    active_count = sum(1 for account in accounts if account.is_active)
    inactive_count = len(accounts) - active_count

    return {
        "active_count": active_count,
        "inactive_count": inactive_count,
        "accounts": accounts,
        "account_types": ACCOUNT_TYPES,
        "currencies": CURRENCIES,
    }

def get_account(db: Session, user_id: int, account_id: int):
    return db.query(Account).filter(Account.id == account_id, Account.user_id == user_id).first()


def create_account(db: Session, user_id: int, data: AccountCreate):
    account = Account(user_id=user_id, name=data.name, account_type=data.account_type, initial_amount=data.initial_amount, currency=data.currency, description=data.description, is_active=True)

    try:
        db.add(account)
        db.commit()
        db.refresh(account)
        return account
    except Exception:
        db.rollback()
        raise


def update_account(db: Session, account: Account, data: AccountUpdate):
    update_data = data.model_dump(exclude_unset=True)

    if not update_data:
        return None

    for field, value in update_data.items():
        setattr(account, field, value)

    account.updated_at = datetime.now(timezone.utc)

    try:
        db.commit()
        db.refresh(account)
        return account
    except Exception:
        db.rollback()
        raise


def update_account_status(db: Session, account: Account, is_active: bool):
    if account.is_active != is_active:
        account.is_active = is_active
        account.deactivated_at = None if is_active else datetime.now(timezone.utc)
        account.updated_at = datetime.now(timezone.utc)

    try:
        db.commit()
        db.refresh(account)
        return account
    except Exception:
        db.rollback()
        raise

