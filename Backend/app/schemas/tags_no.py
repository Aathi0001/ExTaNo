from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class NoteTagCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    color: Optional[str] = Field(default=None, max_length=7)


class NoteTagUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=50)
    color: Optional[str] = Field(default=None, max_length=7)


class NoteTagResponse(BaseModel):
    id: int
    name: str
    color: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True