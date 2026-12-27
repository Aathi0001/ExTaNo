
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import select

from app.databases.base import Base
from app.databases.connection import engine, SessionLocal
from app.models.core import ColorPalette
from app.models.expense import Account, Category, PaymentMethod

# Import every model module so SQLAlchemy registers all tables.
from app.models import core, expense, notes, task


PALETTE = [
    # Notes
    ("Dark Grey", "#3A3A3A", "note"),
    ("White", "#FFFFFF", "note"),
    ("Lavender", "#B39DDB", "note"),
    ("Sky Blue", "#81D4FA", "note"),
    ("Mint", "#80CBC4", "note"),
    ("Sage", "#A5C9A5", "note"),
    ("Peach", "#FFCCBC", "note"),
    ("Rose", "#F48FB1", "note"),
    ("Butter", "#FFF59D", "note"),
    ("Slate", "#90A4AE", "note"),

    # Folders
    ("Blue", "#64B5F6", "folder"),
    ("Purple", "#9575CD", "folder"),
    ("Green", "#81C784", "folder"),
    ("Orange", "#FFB74D", "folder"),
    ("Pink", "#F06292", "folder"),
    ("Grey", "#90A4AE", "folder"),
    ("Teal", "#4DB6AC", "folder"),
    ("Red", "#E57373", "folder"),
    ("Indigo", "#7986CB", "folder"),
    ("Lime", "#AED581", "folder"),

    # Tags
    ("Red", "#EF5350", "tag"),
    ("Orange", "#FFA726", "tag"),
    ("Yellow", "#FDD835", "tag"),
    ("Green", "#66BB6A", "tag"),
    ("Teal", "#26A69A", "tag"),
    ("Blue", "#42A5F5", "tag"),
    ("Purple", "#AB47BC", "tag"),
    ("Pink", "#EC407A", "tag"),
    ("Indigo", "#5C6BC0", "tag"),
    ("Lime", "#9CCC65", "tag"),
    ("Brown", "#8D6E63", "tag"),
    ("Grey", "#78909C", "tag"),

    # Categories
    ("Crimson", "#E53935", "category"),
    ("Coral", "#FF7043", "category"),
    ("Amber", "#FFB300", "category"),
    ("Forest Green", "#43A047", "category"),
    ("Emerald", "#00A884", "category"),
    ("Ocean Blue", "#1E88E5", "category"),
    ("Royal Blue", "#3949AB", "category"),
    ("Violet", "#8E24AA", "category"),
    ("Magenta", "#D81B60", "category"),
    ("Turquoise", "#00ACC1", "category"),
    ("Olive", "#827717", "category"),
    ("Brown", "#795548", "category"),

    # Accounts
    ("Emerald", "#2EAD72", "account"),
    ("Blue", "#3985D6", "account"),
    ("Violet", "#8967CE", "account"),
    ("Amber", "#D99A32", "account"),
    ("Rose", "#D66A83", "account"),
    ("Slate", "#718096", "account"),
    ("Teal", "#269C9C", "account"),
    ("Coral", "#E47759", "account"),
    ("Indigo", "#5967B1", "account"),
    ("Olive", "#8B9950", "account"),

    # Payment methods
    ("Blue", "#4285D4", "payment_method"),
    ("Green", "#34A853", "payment_method"),
    ("Purple", "#9575CD", "payment_method"),
    ("Orange", "#F2994A", "payment_method"),
    ("Teal", "#26A69A", "payment_method"),
    ("Grey", "#78909C", "payment_method"),
    ("Red", "#E57373", "payment_method"),
    ("Pink", "#EC407A", "payment_method"),
    ("Indigo", "#5C6BC0", "payment_method"),
    ("Cyan", "#26C6DA", "payment_method"),
]


# Priority order is preserved by position.
CATEGORY_DEFAULTS = [
    ("Food", "expense", "utensils", "Crimson", None),
    ("Groceries", "expense", "shopping-basket", "Coral", "Food"),
    ("Restaurants", "expense", "coffee", "Amber", "Food"),
    ("Health", "expense", "heart-pulse", "Magenta", None),
    ("Salary", "income", "wallet", "Brown", None),
    ("Others", "expense", "ellipsis", "Olive", None),
    ("Shopping", "expense", "shopping-bag", "Violet", None),
    ("Bills", "expense", "receipt", "Ocean Blue", None),
    ("Utilities", "expense", "zap", "Royal Blue", None),
    ("Transport", "expense", "car", "Forest Green", None),
    ("Entertainment", "expense", "clapperboard", "Turquoise", None),
]

PAYMENT_METHOD_DEFAULTS = [
    ("UPI", "upi", "Blue", "smartphone"),
    ("Cash", "cash", "Green", "banknote"),
    ("Card", "card", "Purple", "credit-card"),
]

def get_now():
    return datetime.now(timezone.utc)


def seed_palette(db):
    existing = {
        (color.name, color.color_type): color
        for color in db.scalars(select(ColorPalette)).all()
    }

    next_positions = {}
    for color_type in {item[2] for item in PALETTE}:
        current = db.scalars(select(ColorPalette).where(ColorPalette.color_type == color_type)).all()
        next_positions[color_type] = max((color.position for color in current), default=-1) + 1

    for name, hex_code, color_type in PALETTE:
        if (name, color_type) in existing:
            continue

        color = ColorPalette(name=name, hex_code=hex_code, color_type=color_type, position=next_positions[color_type], is_active=True, created_at=get_now())
        db.add(color)
        db.flush()
        existing[(name, color_type)] = color
        next_positions[color_type] += 1

    return existing


def seed_account(db, user_id, colors):
    account = db.scalar(select(Account).where(Account.user_id == user_id, Account.name == "Cash"))

    if account:
        return account

    account = Account(user_id=user_id, name="Cash", account_type="cash", initial_amount=Decimal("0.00"), currency="INR", color_id=colors[("Emerald", "account")].id, icon="wallet", description="Default cash account", is_active=True, created_at=get_now(), updated_at=get_now())
    db.add(account)
    db.flush()

    return account


def seed_categories(db, user_id, colors):
    categories = {}

    for name, category_type, icon, color_name, parent_name in CATEGORY_DEFAULTS:
        category = db.scalar(select(Category).where(Category.user_id == user_id, Category.name == name, Category.category_type == category_type))

        if category:
            categories[name] = category
            continue

        parent = categories.get(parent_name) if parent_name else None
        category = Category(user_id=user_id, name=name, category_type=category_type, icon=icon, color_id=colors[(color_name, "category")].id, parent_id=parent.id if parent else None, description=f"Default {category_type} category", is_active=True, created_at=get_now(), updated_at=get_now())
        db.add(category)
        db.flush()
        categories[name] = category

    return categories

def seed_payment_methods(db, user_id, account, colors):
    for name, method_type, color_name, icon in PAYMENT_METHOD_DEFAULTS:
        existing = db.scalar(select(PaymentMethod).where(PaymentMethod.user_id == user_id, PaymentMethod.name == name))

        if existing:
            continue

        method = PaymentMethod(user_id=user_id, name=name, method_type=method_type, color_id=colors[(color_name, "payment_method")].id, account_id=account.id if name == "Cash" else None, icon=icon, description=f"Default {name} payment method", is_active=True, created_at=get_now(), updated_at=get_now())
        db.add(method)

    db.flush()


def initialize_database():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        seed_palette(db)
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def seed_user_defaults(user_id):
    db = SessionLocal()
    try:
        colors = seed_palette(db)
        db.flush()

        account = seed_account(db, user_id, colors)
        seed_categories(db, user_id, colors)
        seed_payment_methods(db, user_id, account, colors)

        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
