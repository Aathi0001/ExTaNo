from datetime import datetime, timezone
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy import desc, or_, select
from sqlalchemy.orm import Session

# Adjust model & schema import paths to match your project structure
from app.models.notes import (
    Note,
    NoteAttachment,
    NoteBlock,
    NoteListItem,
    NoteTag,
    NoteTagMapping,
)
from app.schemas.notes_recent import (
    NoteAttachmentOut,
    NoteBlockIn,
    NoteBlockOut,
    NoteCardOut,
    NoteCreate,
    NoteDetailOut,
    NoteListItemOut,
    NoteListResponse,
    NoteUpdate,
    TagBadge,
)


def _get_note_tags(db: Session, user_id: int, note_id: int) -> list[TagBadge]:
    rows = (
        db.execute(
            select(NoteTag)
            .join(NoteTagMapping, NoteTagMapping.tag_id == NoteTag.id)
            .where(
                NoteTagMapping.note_id == note_id,
                NoteTagMapping.user_id == user_id,
            )
            .order_by(NoteTag.name.asc())
        )
        .scalars()
        .all()
    )
    return [TagBadge.model_validate(tag) for tag in rows]


def _sync_note_tags(db: Session, user_id: int, note_id: int, tag_ids: list[int]) -> None:
    db.query(NoteTagMapping).filter(
        NoteTagMapping.note_id == note_id,
        NoteTagMapping.user_id == user_id,
    ).delete(synchronize_session=False)

    if not tag_ids:
        return

    valid_tag_ids = (
        db.execute(
            select(NoteTag.id).where(
                NoteTag.user_id == user_id,
                NoteTag.id.in_(set(tag_ids)),
            )
        )
        .scalars()
        .all()
    )
    for tag_id in valid_tag_ids:
        db.add(NoteTagMapping(user_id=user_id, note_id=note_id, tag_id=tag_id))


def _save_blocks(db: Session, user_id: int, note_id: int, blocks: list[NoteBlockIn]) -> None:
    db.query(NoteBlock).filter(
        NoteBlock.note_id == note_id,
        NoteBlock.user_id == user_id,
    ).delete(synchronize_session=False)

    for idx, block_in in enumerate(blocks):
        block = NoteBlock(
            user_id=user_id,
            note_id=note_id,
            block_type=block_in.block_type,
            content=block_in.content,
            position=block_in.position if block_in.position is not None else idx,
        )
        db.add(block)
        db.flush()

        for item_idx, item_in in enumerate(block_in.list_items):
            db.add(
                NoteListItem(
                    user_id=user_id,
                    block_id=block.id,
                    content=item_in.content,
                    is_completed=item_in.is_completed,
                    position=item_in.position if item_in.position is not None else item_idx,
                )
            )


def _get_user_note_or_404(db: Session, user_id: int, note_id: int) -> Note:
    note = (
        db.execute(
            select(Note).where(
                Note.id == note_id,
                Note.user_id == user_id,
                Note.is_deleted.is_(False),
            )
        )
        .scalars()
        .first()
    )
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return note


def _build_note_card(db: Session, user_id: int, note: Note) -> NoteCardOut:
    blocks = (
        db.execute(
            select(NoteBlock)
            .where(NoteBlock.note_id == note.id, NoteBlock.user_id == user_id)
            .order_by(NoteBlock.position.asc(), NoteBlock.id.asc())
        )
        .scalars()
        .all()
    )

    preview: Optional[str] = None
    thumbnail_url: Optional[str] = None

    if not note.is_locked:
        for block in blocks:
            if preview is None and block.block_type == "text" and block.content:
                text = block.content.strip()
                preview = text[:160] + ("..." if len(text) > 160 else "")
            if thumbnail_url is None:
                att = (
                    db.execute(
                        select(NoteAttachment)
                        .where(
                            NoteAttachment.block_id == block.id,
                            NoteAttachment.user_id == user_id,
                            NoteAttachment.file_type == "image",
                        )
                        .order_by(NoteAttachment.id.asc())
                    )
                    .scalars()
                    .first()
                )
                if att:
                    thumbnail_url = att.file_path
            if preview is not None and thumbnail_url is not None:
                break

    return NoteCardOut(
        id=note.id,
        folder_id=note.folder_id,
        group_id=note.group_id,
        title=note.title,
        note_type=note.note_type,
        color=note.color,
        is_pinned=note.is_pinned,
        is_locked=note.is_locked,
        is_liked=note.is_liked,
        is_archived=note.is_archived,
        preview=preview,
        thumbnail_url=thumbnail_url,
        tags=_get_note_tags(db, user_id, note.id),
        created_at=note.created_at,
        updated_at=note.updated_at,
    )


def _build_note_detail(db: Session, user_id: int, note: Note) -> NoteDetailOut:
    blocks = (
        db.execute(
            select(NoteBlock)
            .where(NoteBlock.note_id == note.id, NoteBlock.user_id == user_id)
            .order_by(NoteBlock.position.asc(), NoteBlock.id.asc())
        )
        .scalars()
        .all()
    )

    block_outs: list[NoteBlockOut] = []
    for block in blocks:
        items = (
            db.execute(
                select(NoteListItem)
                .where(NoteListItem.block_id == block.id, NoteListItem.user_id == user_id)
                .order_by(NoteListItem.position.asc(), NoteListItem.id.asc())
            )
            .scalars()
            .all()
        )
        attachments = (
            db.execute(
                select(NoteAttachment)
                .where(NoteAttachment.block_id == block.id, NoteAttachment.user_id == user_id)
                .order_by(NoteAttachment.id.asc())
            )
            .scalars()
            .all()
        )
        block_outs.append(
            NoteBlockOut(
                id=block.id,
                block_type=block.block_type,
                content=block.content,
                position=block.position,
                list_items=[NoteListItemOut.model_validate(i) for i in items],
                attachments=[NoteAttachmentOut.model_validate(a) for a in attachments],
            )
        )

    return NoteDetailOut(
        id=note.id,
        folder_id=note.folder_id,
        group_id=note.group_id,
        title=note.title,
        note_type=note.note_type,
        color=note.color,
        position=note.position,
        is_pinned=note.is_pinned,
        is_locked=note.is_locked,
        is_liked=note.is_liked,
        is_archived=note.is_archived,
        blocks=block_outs,
        tags=_get_note_tags(db, user_id, note.id),
        created_at=note.created_at,
        updated_at=note.updated_at,
    )


def list_recent_notes(
    db: Session,
    user_id: int,
    q: Optional[str] = None,
    collection_filter: Optional[str] = None,
    folder_id: Optional[int] = None,
    tag_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 20,
) -> NoteListResponse:
    stmt = select(Note).where(
        Note.user_id == user_id,
        Note.is_deleted.is_(False),
    )

    if collection_filter == "archived":
        stmt = stmt.where(Note.is_archived.is_(True))
    else:
        stmt = stmt.where(Note.is_archived.is_(False))
        if collection_filter == "pinned":
            stmt = stmt.where(Note.is_pinned.is_(True))
        elif collection_filter == "locked":
            stmt = stmt.where(Note.is_locked.is_(True))
        elif collection_filter == "liked":
            stmt = stmt.where(Note.is_liked.is_(True))

    if folder_id is not None:
        stmt = stmt.where(Note.folder_id == folder_id)

    if tag_id is not None:
        stmt = stmt.join(NoteTagMapping, NoteTagMapping.note_id == Note.id).where(
            NoteTagMapping.tag_id == tag_id,
            NoteTagMapping.user_id == user_id,
        )

    if q and q.strip():
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(or_(Note.title.ilike(pattern)))

    stmt = (
        stmt.order_by(desc(Note.is_pinned), desc(Note.updated_at), desc(Note.id))
        .offset(skip)
        .limit(limit + 1)
    )

    notes = list(db.execute(stmt).scalars().all())
    has_more = len(notes) > limit
    page_notes = notes[:limit]

    return NoteListResponse(
        items=[_build_note_card(db, user_id, n) for n in page_notes],
        has_more=has_more,
        next_skip=skip + limit if has_more else None,
    )


def get_note_detail(db: Session, user_id: int, note_id: int) -> NoteDetailOut:
    note = _get_user_note_or_404(db, user_id, note_id)
    return _build_note_detail(db, user_id, note)


def create_note(db: Session, user_id: int, payload: NoteCreate) -> NoteDetailOut:
    note = Note(
        user_id=user_id,
        title=(payload.title or "Untitled").strip() or "Untitled",
        note_type=payload.note_type,
        folder_id=payload.folder_id,
        group_id=payload.group_id,
        color=payload.color,
        is_pinned=payload.is_pinned,
        is_locked=payload.is_locked,
        is_liked=payload.is_liked,
    )
    db.add(note)
    db.flush()

    if payload.blocks:
        _save_blocks(db, user_id, note.id, payload.blocks)

    if payload.tag_ids:
        _sync_note_tags(db, user_id, note.id, payload.tag_ids)

    db.commit()
    db.refresh(note)
    return _build_note_detail(db, user_id, note)


def update_note(db: Session, user_id: int, note_id: int, payload: NoteUpdate) -> NoteDetailOut:
    note = _get_user_note_or_404(db, user_id, note_id)
    update_data = payload.model_dump(exclude_unset=True)

    tag_ids = update_data.pop("tag_ids", None)
    blocks = update_data.pop("blocks", None)

    for field, value in update_data.items():
        if field == "title" and value is not None:
            value = value.strip() or "Untitled"
        setattr(note, field, value)

    if blocks is not None:
        _save_blocks(db, user_id, note.id, payload.blocks or [])

    if tag_ids is not None:
        _sync_note_tags(db, user_id, note.id, tag_ids)

    note.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(note)
    return _build_note_detail(db, user_id, note)


def delete_note(db: Session, user_id: int, note_id: int) -> dict[str, str]:
    note = _get_user_note_or_404(db, user_id, note_id)
    note.is_deleted = True
    note.deleted_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Note deleted successfully"}