from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.expense import Account
from app.schemas.account_ex import AccountCreate, AccountUpdate


def get_accounts(db: Session, user_id: int):
    accounts = db.query(Account).filter(
        Account.user_id == user_id
    ).order_by(Account.created_at.desc()).all()

    active_count = sum(1 for account in accounts if account.is_active)
    inactive_count = len(accounts) - active_count

    return {
        "active_count": active_count,
        "inactive_count": inactive_count,
        "accounts": accounts
    }


def get_account(db: Session, user_id: int, account_id: int):
    return db.query(Account).filter(
        Account.id == account_id,
        Account.user_id == user_id
    ).first()


def create_account(db: Session, user_id: int, data: AccountCreate):
    account = Account(
        user_id=user_id,
        name=data.name,
        account_type=data.account_type,
        initial_amount=data.initial_amount,
        currency=data.currency,
        description=data.description,
        is_active=True
    )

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

