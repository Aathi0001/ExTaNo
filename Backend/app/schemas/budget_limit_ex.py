from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class BudgetCategoryCreate(BaseModel):
    category_id: int
    allocated_amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class BudgetCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    period_type: str = Field(min_length=1, max_length=20)
    start_date: date
    end_date: date
    description: str | None = None
    categories: list[BudgetCategoryCreate] = Field(default_factory=list)


class BudgetUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    amount: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    period_type: str | None = Field(default=None, min_length=1, max_length=20)
    start_date: date | None = None
    end_date: date | None = None
    description: str | None = None
    categories: list[BudgetCategoryCreate] | None = None


class BudgetStatusUpdate(BaseModel):
    is_active: bool


class BudgetCategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    category_id: int
    category_name: str
    icon: str | None
    color: str | None
    allocated_amount: Decimal


class BudgetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    amount: Decimal
    period_type: str
    start_date: date
    end_date: date
    description: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    categories: list[BudgetCategoryResponse] = Field(default_factory=list)


class BudgetListResponse(BaseModel):
    total_count: int
    budgets: list[BudgetResponse]

