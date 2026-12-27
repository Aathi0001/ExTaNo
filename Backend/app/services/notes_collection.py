from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

# Adjust model path to match your project structure
from app.models.notes import Note, NoteFolder
from app.schemas.notes_collection import (
    CollectionSummaryOut,
    NoteFolderCreate,
    NoteFolderOut,
    NoteFolderUpdate,
)


def _get_user_folder_or_404(db: Session, user_id: int, folder_id: int) -> NoteFolder:
    folder = (
        db.execute(
            select(NoteFolder).where(
                NoteFolder.id == folder_id,
                NoteFolder.user_id == user_id,
                NoteFolder.is_deleted.is_(False),
            )
        )
        .scalars()
        .first()
    )
    if not folder:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Folder not found")
    return folder


def _build_folder_out(db: Session, user_id: int, folder: NoteFolder) -> NoteFolderOut:
    note_count = (
        db.execute(
            select(func.count(Note.id)).where(
                Note.user_id == user_id,
                Note.folder_id == folder.id,
                Note.is_deleted.is_(False),
                Note.is_archived.is_(False),
            )
        ).scalar()
        or 0
    )
    return NoteFolderOut(
        id=folder.id,
        group_id=folder.group_id,
        parent_id=folder.parent_id,
        name=folder.name,
        description=folder.description,
        color=folder.color,
        position=folder.position,
        is_locked=folder.is_locked,
        is_archived=folder.is_archived,
        note_count=note_count,
        created_at=folder.created_at,
        updated_at=folder.updated_at,
    )


def get_collection_summary(db: Session, user_id: int) -> CollectionSummaryOut:
    base_note = (
        Note.user_id == user_id,
        Note.is_deleted.is_(False),
        Note.is_archived.is_(False),
    )

    pinned_count = (
        db.execute(select(func.count(Note.id)).where(*base_note, Note.is_pinned.is_(True))).scalar()
        or 0
    )
    locked_count = (
        db.execute(select(func.count(Note.id)).where(*base_note, Note.is_locked.is_(True))).scalar()
        or 0
    )
    liked_count = (
        db.execute(select(func.count(Note.id)).where(*base_note, Note.is_liked.is_(True))).scalar()
        or 0
    )
    archived_count = (
        db.execute(
            select(func.count(Note.id)).where(
                Note.user_id == user_id,
                Note.is_deleted.is_(False),
                Note.is_archived.is_(True),
            )
        ).scalar()
        or 0
    )

    folders = list(
        db.execute(
            select(NoteFolder)
            .where(
                NoteFolder.user_id == user_id,
                NoteFolder.is_deleted.is_(False),
                NoteFolder.is_archived.is_(False),
            )
            .order_by(NoteFolder.position.asc(), NoteFolder.name.asc())
        )
        .scalars()
        .all()
    )

    return CollectionSummaryOut(
        pinned_count=pinned_count,
        locked_count=locked_count,
        liked_count=liked_count,
        archived_count=archived_count,
        folders=[_build_folder_out(db, user_id, f) for f in folders],
    )


def list_folders(db: Session, user_id: int) -> list[NoteFolderOut]:
    folders = list(
        db.execute(
            select(NoteFolder)
            .where(
                NoteFolder.user_id == user_id,
                NoteFolder.is_deleted.is_(False),
            )
            .order_by(NoteFolder.position.asc(), NoteFolder.name.asc())
        )
        .scalars()
        .all()
    )
    return [_build_folder_out(db, user_id, f) for f in folders]


def create_folder(db: Session, user_id: int, payload: NoteFolderCreate) -> NoteFolderOut:
    folder = NoteFolder(
        user_id=user_id,
        name=payload.name.strip(),
        description=payload.description.strip() if payload.description else None,
        color=payload.color,
        group_id=payload.group_id,
        parent_id=payload.parent_id,
        position=payload.position,
        is_locked=payload.is_locked,
    )
    db.add(folder)
    db.commit()
    db.refresh(folder)
    return _build_folder_out(db, user_id, folder)


def update_folder(
    db: Session, user_id: int, folder_id: int, payload: NoteFolderUpdate
) -> NoteFolderOut:
    folder = _get_user_folder_or_404(db, user_id, folder_id)
    update_data = payload.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        if field == "name" and value is not None:
            value = value.strip()
        setattr(folder, field, value)

    folder.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(folder)
    return _build_folder_out(db, user_id, folder)


def delete_folder(db: Session, user_id: int, folder_id: int) -> dict[str, str]:
    folder = _get_user_folder_or_404(db, user_id, folder_id)
    folder.is_deleted = True
    folder.deleted_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Folder deleted successfully"}