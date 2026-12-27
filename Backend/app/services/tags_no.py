from sqlalchemy import select
from sqlalchemy.orm import Session

# Adjust model path to match your project structure
from app.models.notes import NoteTag
from app.schemas.tags_no import NoteTagCreate, NoteTagUpdate


def get_note_tags(db: Session, user_id: int) -> list[NoteTag]:
    return list(
        db.execute(
            select(NoteTag)
            .where(NoteTag.user_id == user_id)
            .order_by(NoteTag.name.asc())
        )
        .scalars()
        .all()
    )


def get_note_tag(db: Session, user_id: int, tag_id: int) -> NoteTag | None:
    return (
        db.execute(
            select(NoteTag).where(NoteTag.id == tag_id, NoteTag.user_id == user_id)
        )
        .scalars()
        .first()
    )


def create_note_tag(db: Session, user_id: int, data: NoteTagCreate) -> NoteTag:
    clean_name = data.name.strip()
    existing = (
        db.execute(
            select(NoteTag).where(
                NoteTag.user_id == user_id,
                NoteTag.name.ilike(clean_name),
            )
        )
        .scalars()
        .first()
    )
    if existing:
        raise ValueError("Tag with this name already exists")

    tag = NoteTag(
        user_id=user_id,
        name=clean_name,
        color=data.color,
    )
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag


def update_note_tag(
    db: Session, tag: NoteTag, data: NoteTagUpdate
) -> NoteTag | None:
    update_data = data.model_dump(exclude_unset=True)
    if not update_data:
        return None

    if "name" in update_data and update_data["name"] is not None:
        clean_name = update_data["name"].strip()
        existing = (
            db.execute(
                select(NoteTag).where(
                    NoteTag.user_id == tag.user_id,
                    NoteTag.name.ilike(clean_name),
                    NoteTag.id != tag.id,
                )
            )
            .scalars()
            .first()
        )
        if existing:
            raise ValueError("Tag with this name already exists")
        tag.name = clean_name

    if "color" in update_data:
        tag.color = update_data["color"]

    db.commit()
    db.refresh(tag)
    return tag


def delete_note_tag(db: Session, tag: NoteTag) -> None:
    db.delete(tag)
    db.commit()