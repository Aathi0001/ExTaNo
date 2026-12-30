
class ColorPaletteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    hex_code: str
    color_type: str
    position: int


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category_type: CategoryType
    icon: str | None
    color_id: int | None
    parent_id: int | None
    description: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime


class CategoryCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    category_type: CategoryType
    icon: str | None = Field(default="tag", max_length=100)
    color_id: int | None = Field(default=None, gt=0)
    parent_id: int | None = Field(default=None, gt=0)
    description: str | None = Field(default=None, max_length=500)


class CategoryUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=100)
    icon: str | None = Field(default=None, max_length=100)
    color_id: int | None = Field(default=None, gt=0)
    parent_id: int | None = Field(default=None, gt=0)
    description: str | None = Field(default=None, max_length=500)


class CategoryStatusUpdate(BaseModel):
    is_active: bool




class CategoryListResponse(BaseModel):
    categories: list[CategoryResponse]
    colors: list[ColorPaletteResponse]
    category_types: list[dict[str, str]]
    active_expense_count: int
    active_income_count: int
    inactive_expense_count: int
    inactive_income_count: int
