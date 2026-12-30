from datetime import datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.utils.options import VALID_CURRENCIES
from app.utils.enums import CategoryType
from app.utils.enums import BudgetPeriodType


def validate_budget_dates(start_date: date | None, end_date: date | None):
    if start_date is None or end_date is None:
        return

    if end_date < start_date:
        raise ValueError("End date cannot be before start date")

    if (end_date - start_date).days >= 366:
        raise ValueError("Budget period cannot exceed 366 days")


class BudgetTimeline(BaseModel):
    month: int
    label: str
    budget_count: int
    active_count: int
    inactive_count: int
    closed_count: int


class CategoryDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category_type: CategoryType
    icon: str | None
    color_id: int | None
    color_hex: str | None = None
    parent_id: int | None
    is_active: bool


class BudgetCategoryDetail(BaseModel):
    category_id: int = Field(gt=0)
    category_detail: list[CategoryDetail] = Field(default_factory=list)
    allocated_amount: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    spent_amount: Decimal | None = Field(ge=0, max_digits=12, decimal_places=2)


class BudgetDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    parent_budget_id: int | None
    name: str
    amount: Decimal
    period_type: BudgetPeriodType
    start_date: date
    end_date: date
    repeat: bool
    spent_amount: Decimal | None
    remaining_amount: Decimal | None
    is_closed: bool
    closed_at: datetime | None
    description: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    categories: list[BudgetCategoryDetail] = Field(default_factory=list)


class BudgetListResponse(BaseModel):
    year: int
    selected_month: int | None
    timeline: list[BudgetTimeline]
    budgets: list[BudgetDetail]
    active_count: int
    inactive_count: int
    closed_count: int


class BudgetCategoryUpsert(BaseModel):
    category_id: int = Field(gt=0)
    allocated_amount: Decimal = Field(ge=0, max_digits=12, decimal_places=2)


class BudgetCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    period_type: BudgetPeriodType
    start_date: date
    end_date: date
    repeat: bool = False
    parent_budget_id: int | None = Field(default=None, gt=0)
    description: str | None = Field(default=None, max_length=500)
    categories: list[BudgetCategoryUpsert] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_dates(self):
        validate_budget_dates(self.start_date, self.end_date)
        return self


class BudgetUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=100)
    amount: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    period_type: BudgetPeriodType | None = None
    start_date: date | None = None
    end_date: date | None = None
    repeat: bool | None = None
    description: str | None = Field(default=None, max_length=500)
    categories: list[BudgetCategoryUpsert] | None = None

    @model_validator(mode="after")
    def validate_dates(self):
        validate_budget_dates(self.start_date, self.end_date)
        return self

class BudgetStatusUpdate(BaseModel):
    is_active: bool


