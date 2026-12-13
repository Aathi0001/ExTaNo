
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    category_type: Literal["expense", "income"]
    icon: str = Field(default="tag", min_length=1, max_length=50)
    color: str = Field(default="#64748B", pattern=r"^#[0-9A-Fa-f]{6}$")
    parent_id: int | None = None
    description: str | None = None


class CategoryUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    icon: str | None = Field(default=None, min_length=1, max_length=50)
    color: str | None = Field(default=None, pattern=r"^#[0-9A-Fa-f]{6}$")
    parent_id: int | None = None
    description: str | None = None


class CategoryStatusUpdate(BaseModel):
    is_active: bool


class CategoryResponse(BaseModel):
    id: int
    name: str
    category_type: str
    icon: str
    color: str | None = Field(default="#64748B", validation_alias="background_color")
    parent_id: int | None
    description: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class ColorPaletteResponse(BaseModel):
    id: int
    name: str
    hex_code: str
    color_type: str
    position: int

    model_config = ConfigDict(from_attributes=True)
