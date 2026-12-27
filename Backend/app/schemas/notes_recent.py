from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class TagBadge(BaseModel):
    id: int
    name: str
    color: Optional[str] = None

    class Config:
        from_attributes = True


class NoteListItemIn(BaseModel):
    content: str = Field(..., max_length=1000)
    is_completed: bool = False
    position: int = 0


class NoteListItemOut(NoteListItemIn):
    id: int

    class Config:
        from_attributes = True


class NoteAttachmentOut(BaseModel):
    id: int
    file_name: str
    file_path: str
    file_type: str
    mime_type: Optional[str] = None
    file_size: int = 0

    class Config:
        from_attributes = True


class NoteBlockIn(BaseModel):
    block_type: str = Field(..., max_length=30)  # "text", "checklist", "image", "file", "drawing"
    content: Optional[str] = None
    position: int = 0
    list_items: list[NoteListItemIn] = Field(default_factory=list)


class NoteBlockOut(BaseModel):
    id: int
    block_type: str
    content: Optional[str] = None
    position: int
    list_items: list[NoteListItemOut] = Field(default_factory=list)
    attachments: list[NoteAttachmentOut] = Field(default_factory=list)

    class Config:
        from_attributes = True


class NoteCardOut(BaseModel):
    id: int
    folder_id: Optional[int] = None
    group_id: Optional[int] = None
    title: str
    note_type: str
    color: Optional[str] = None
    is_pinned: bool
    is_locked: bool
    is_liked: bool
    is_archived: bool
    preview: Optional[str] = None
    thumbnail_url: Optional[str] = None
    tags: list[TagBadge] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class NoteListResponse(BaseModel):
    items: list[NoteCardOut]
    has_more: bool
    next_skip: Optional[int] = None


class NoteDetailOut(BaseModel):
    id: int
    folder_id: Optional[int] = None
    group_id: Optional[int] = None
    title: str
    note_type: str
    color: Optional[str] = None
    position: int
    is_pinned: bool
    is_locked: bool
    is_liked: bool
    is_archived: bool
    blocks: list[NoteBlockOut] = Field(default_factory=list)
    tags: list[TagBadge] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class NoteCreate(BaseModel):
    title: str = Field(default="Untitled", max_length=200)
    note_type: str = Field(default="text", max_length=30)
    folder_id: Optional[int] = None
    group_id: Optional[int] = None
    color: Optional[str] = Field(default=None, max_length=7)
    is_pinned: bool = False
    is_locked: bool = False
    is_liked: bool = False
    tag_ids: list[int] = Field(default_factory=list)
    blocks: list[NoteBlockIn] = Field(default_factory=list)


class NoteUpdate(BaseModel):
    title: Optional[str] = Field(default=None, max_length=200)
    note_type: Optional[str] = Field(default=None, max_length=30)
    folder_id: Optional[int] = None
    group_id: Optional[int] = None
    color: Optional[str] = Field(default=None, max_length=7)
    is_pinned: Optional[bool] = None
    is_locked: Optional[bool] = None
    is_liked: Optional[bool] = None
    is_archived: Optional[bool] = None
    tag_ids: Optional[list[int]] = None
    blocks: Optional[list[NoteBlockIn]] = None