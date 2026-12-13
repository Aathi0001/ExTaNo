
from sqlalchemy.orm import Session
from app.models.expense import ExpenseTag, ExpenseTagMapping


def get_expense_tags(db: Session, user_id: int):
    return db.query(ExpenseTag).filter(ExpenseTag.user_id == user_id).order_by(ExpenseTag.name).all()


def get_expense_tag(db: Session, user_id: int, tag_id: int):
    return db.query(ExpenseTag).filter(ExpenseTag.id == tag_id, ExpenseTag.user_id == user_id).first()


def create_expense_tag(db: Session, user_id: int, data):
    name = data.name.strip()
    if not name: raise ValueError("Tag name cannot be empty")
    if db.query(ExpenseTag).filter(ExpenseTag.user_id == user_id, ExpenseTag.name.ilike(name)).first(): raise ValueError("A tag with this name already exists")
    tag = ExpenseTag(user_id=user_id, name=name, color=data.color)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag


def update_expense_tag(db: Session, tag: ExpenseTag, data):
    values = data.model_dump(exclude_unset=True)
    if not values: return None
    if "name" in values:
        values["name"] = values["name"].strip()
        if not values["name"]: raise ValueError("Tag name cannot be empty")
        if db.query(ExpenseTag).filter(ExpenseTag.user_id == tag.user_id, ExpenseTag.name.ilike(values["name"]), ExpenseTag.id != tag.id).first(): raise ValueError("A tag with this name already exists")
    for key, value in values.items(): setattr(tag, key, value)
    db.commit()
    db.refresh(tag)
    return tag


def delete_expense_tag(db: Session, tag: ExpenseTag):
    db.query(ExpenseTagMapping).filter(ExpenseTagMapping.tag_id == tag.id, ExpenseTagMapping.user_id == tag.user_id).delete(synchronize_session=False)
    db.delete(tag)
    db.commit()
