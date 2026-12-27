from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.expense import Account, ColorPalette
from app.schemas.expense import AccountCreate, AccountUpdate, AccountResponse, ColorOption
from app.utils.options import ACCOUNT_TYPES, CURRENCIES


def _get_color(db: Session, color_id: int | None):
    if color_id is None:
        return None

    color = db.query(ColorPalette).filter(ColorPalette.id == color_id).first()

    if color is None:
        raise ValueError("Invalid color selection")

    return color


def _account_response(account: Account, color: ColorPalette | None = None):
    response = AccountResponse.model_validate(account).model_dump()
    response["color"] = ColorOption.model_validate(color).model_dump() if color else None
    return response


def get_accounts(db: Session, user_id: int):
    accounts = db.query(Account).filter(Account.user_id == user_id).order_by(Account.created_at.desc()).all()
    colors = db.query(ColorPalette).order_by(ColorPalette.id).all()

    color_map = {color.id: color for color in colors}
    active_accounts = []
    inactive_accounts = []

    for account in accounts:
        color = color_map.get(account.color_id)
        response = _account_response(account, color)

        if account.is_active:
            active_accounts.append(response)
        else:
            inactive_accounts.append(response)

    return {
        "active_count": len(active_accounts),
        "inactive_count": len(inactive_accounts),
        "active_accounts": active_accounts,
        "inactive_accounts": inactive_accounts,
        "colors": [ColorOption.model_validate(color).model_dump() for color in colors],
        "account_types": ACCOUNT_TYPES,
        "currencies": CURRENCIES,
    }


def get_account(db: Session, user_id: int, account_id: int):
    account = db.query(Account).filter(Account.id == account_id, Account.user_id == user_id).first()

    if account is None:
        return None

    color = _get_color(db, account.color_id)
    return _account_response(account, color)


def create_account(db: Session, user_id: int, data: AccountCreate):
    color = _get_color(db, data.color_id)

    account = Account(
        user_id=user_id,
        name=data.name,
        account_type=data.account_type,
        initial_amount=data.initial_amount,
        currency=data.currency,
        icon=data.icon,
        color_id=color.id if color else None,
        description=data.description,
        is_active=True,
    )

    try:
        db.add(account)
        db.commit()
        db.refresh(account)
        return _account_response(account, color)
    except Exception:
        db.rollback()
        raise


def update_account(db: Session, account: Account, data: AccountUpdate):
    update_data = data.model_dump(exclude_unset=True)

    if not update_data:
        return None

    if "color_id" in update_data:
        color = _get_color(db, update_data["color_id"])
    else:
        color = _get_color(db, account.color_id)

    for field, value in update_data.items():
        setattr(account, field, value)

    account.updated_at = datetime.now(timezone.utc)

    try:
        db.commit()
        db.refresh(account)
        return _account_response(account, color)
    except Exception:
        db.rollback()
        raise


def update_account_status(db: Session, account: Account, is_active: bool):
    if account.is_active != is_active:
        now = datetime.now(timezone.utc)
        account.is_active = is_active
        account.deactivated_at = None if is_active else now
        account.updated_at = now

    color = _get_color(db, account.color_id)

    try:
        db.commit()
        db.refresh(account)
        return _account_response(account, color)
    except Exception:
        db.rollback()
        raise