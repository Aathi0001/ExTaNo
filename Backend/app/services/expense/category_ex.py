
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.core import ColorPalette
from app.models.expense import Category
from app.schemas.expense import CategoryCreate, CategoryUpdate
from app.utils.enums import CategoryType, ColorType, get_options


def get_categories(db: Session, user_id: int):
    categories = db.query(Category).filter(Category.user_id == user_id).order_by(Category.category_type, Category.name).all()

    counts = {
        "active_expense_count": 0,
        "active_income_count": 0,
        "inactive_expense_count": 0,
        "inactive_income_count": 0
    }

    for category in categories:
        status = "active" if category.is_active else "inactive"
        category_type = category.category_type
        key = f"{status}_{category_type}_count"
        counts[key] += 1

    return {
        "categories": categories,
        "colors": get_category_colors(db),
        "category_types": get_options(CategoryType),
        **counts
    }


def get_category(db: Session, user_id: int, category_id: int):
    return db.query(Category).filter(Category.id == category_id, Category.user_id == user_id).first()


def get_category_colors(db: Session):
    return db.query(ColorPalette).filter(ColorPalette.color_type == ColorType.CATEGORY.value, ColorPalette.is_active.is_(True)).order_by(ColorPalette.position).all()


def _validate_color(db: Session, color_id: int | None):
    if color_id is None:
        return

    color = db.query(ColorPalette).filter(ColorPalette.id == color_id, ColorPalette.color_type == ColorType.CATEGORY.value, ColorPalette.is_active.is_(True)).first()

    if not color:
        raise ValueError("Invalid category color")


def _validate_parent(db: Session, user_id: int, category_type: str, parent_id: int | None, category_id: int | None = None):
    if parent_id is None:
        return

    if parent_id == category_id:
        raise ValueError("A category cannot be its own parent")

    parent = db.query(Category).filter(Category.id == parent_id, Category.user_id == user_id, Category.category_type == category_type).first()

    if not parent:
        raise ValueError("Invalid parent category")

    visited = set()
    current_id = parent_id

    while current_id is not None:
        if current_id == category_id:
            raise ValueError("A category cannot have one of its descendants as its parent")

        if current_id in visited:
            raise ValueError("Invalid category hierarchy")

        visited.add(current_id)
        current = db.query(Category.parent_id).filter(Category.id == current_id, Category.user_id == user_id).first()
        current_id = current[0] if current else None


def _validate_category_name(db: Session, user_id: int, category_type: str, name: str, category_id: int | None = None):
    query = db.query(Category).filter(Category.user_id == user_id, Category.category_type == category_type, func.lower(Category.name) == name.lower())

    if category_id is not None:
        query = query.filter(Category.id != category_id)

    if query.first():
        raise ValueError("Category already exists")


def create_category(db: Session, user_id: int, data: CategoryCreate):
    _validate_category_name(db, user_id, data.category_type.value, data.name)
    _validate_color(db, data.color_id)
    _validate_parent(db, user_id, data.category_type.value, data.parent_id)

    category = Category(
        user_id=user_id,
        name=data.name,
        category_type=data.category_type.value,
        icon=data.icon,
        color_id=data.color_id,
        parent_id=data.parent_id,
        description=data.description
    )

    db.add(category)
    db.commit()
    db.refresh(category)
    return category


def update_category(db: Session, category: Category, data: CategoryUpdate):
    updates = data.model_dump(exclude_unset=True)

    if not updates:
        return None

    if "name" in updates:
        if updates["name"] is None:
            raise ValueError("Category name cannot be empty")

        _validate_category_name(db, category.user_id, category.category_type, updates["name"], category.id)

    if "color_id" in updates:
        _validate_color(db, updates["color_id"])

    if "parent_id" in updates:
        _validate_parent(db, category.user_id, category.category_type, updates["parent_id"], category.id)

    for key, value in updates.items():
        setattr(category, key, value)

    db.commit()
    db.refresh(category)
    return category


def update_category_status(db: Session, category: Category, is_active: bool):
    category.is_active = is_active
    db.commit()
    db.refresh(category)
    return category
