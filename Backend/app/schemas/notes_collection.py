from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class NoteFolderCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    color: Optional[str] = Field(default=None, max_length=7)
    group_id: Optional[int] = None
    parent_id: Optional[int] = None
    position: int = 0
    is_locked: bool = False


class NoteFolderUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    color: Optional[str] = Field(default=None, max_length=7)
    group_id: Optional[int] = None
    parent_id: Optional[int] = None
    position: Optional[int] = None
    is_locked: Optional[bool] = None
    is_archived: Optional[bool] = None


class NoteFolderOut(BaseModel):
    id: int
    group_id: Optional[int] = None
    parent_id: Optional[int] = None
    name: str
    description: Optional[str] = None
    color: Optional[str] = None
    position: int
    is_locked: bool
    is_archived: bool
    note_count: int = 0
    created_at: datetime
    updated_at: datetime


class CollectionSummaryOut(BaseModel):
    pinned_count: int = 0
    locked_count: int = 0
    liked_count: int = 0
    archived_count: int = 0
    folders: list[NoteFolderOut] = Field(default_factory=list)