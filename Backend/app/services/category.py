
from sqlalchemy.orm import Session
from app.models.expense import Category
from app.models.core import ColorPalette
from app.schemas.category import CategoryCreate, CategoryUpdate


def get_categories(db: Session, user_id: int):
    return db.query(Category).filter(Category.user_id == user_id).order_by(Category.category_type, Category.name).all()


def get_category(db: Session, user_id: int, category_id: int):
    return db.query(Category).filter(Category.id == category_id, Category.user_id == user_id).first()


def get_category_colors(db: Session):
    return db.query(ColorPalette).filter(ColorPalette.color_type == "category", ColorPalette.is_active == True).order_by(ColorPalette.position).all()


def create_category(db: Session, user_id: int, data: CategoryCreate):
    if data.parent_id and not db.query(Category).filter(Category.id == data.parent_id, Category.user_id == user_id, Category.category_type == data.category_type).first():
        raise ValueError("Invalid parent category")
    if db.query(Category).filter(Category.user_id == user_id, Category.name == data.name, Category.category_type == data.category_type).first():
        raise ValueError("Category already exists")
    category = Category(user_id=user_id, name=data.name.strip(), category_type=data.category_type, icon=data.icon, background_color=data.color, parent_id=data.parent_id, description=data.description)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


def update_category(db: Session, category: Category, data: CategoryUpdate):
    updates = data.model_dump(exclude_unset=True)
    if not updates:
        return None
    if "name" in updates and db.query(Category).filter(Category.user_id == category.user_id, Category.category_type == category.category_type, Category.name == updates["name"], Category.id != category.id).first():
        raise ValueError("Category already exists")
    if "parent_id" in updates and updates["parent_id"] and not db.query(Category).filter(Category.id == updates["parent_id"], Category.user_id == category.user_id, Category.category_type == category.category_type).first():
        raise ValueError("Invalid parent category")
    if "color" in updates:
        updates["background_color"] = updates.pop("color")
    for key, value in updates.items():
        setattr(category, key, value.strip() if key == "name" and value else value)
    db.commit()
    db.refresh(category)
    return category


def update_category_status(db: Session, category: Category, is_active: bool):
    category.is_active = is_active
    db.commit()
    db.refresh(category)
    return category
