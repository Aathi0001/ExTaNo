from datetime import datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.utils.options import VALID_CURRENCIES



from app.utils.enums import CategoryType


from app.utils.enums import BudgetPeriodType




# COLOR SCHEMAS

class ColorOption(BaseModel):
    id: int
    name: str
    hex_code: str


# ACCOUNT SCHEMAS

class AccountCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    account_type: str = Field(min_length=1, max_length=30)
    initial_amount: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=12, decimal_places=2)
    currency: str = Field(default="INR", min_length=3, max_length=3)
    icon: str = Field(default="wallet", min_length=1, max_length=50)
    color_id: int | None = Field(default=None, gt=0)
    description: str | None = Field(default=None, max_length=500)

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str) -> str:
        value = value.upper()
        if value not in VALID_CURRENCIES:
            raise ValueError("Unsupported currency")
        return value


class AccountUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=100)
    account_type: str | None = Field(default=None, min_length=1, max_length=30)
    initial_amount: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    icon: str | None = Field(default=None, min_length=1, max_length=50)
    color_id: int | None = Field(default=None, gt=0)
    description: str | None = Field(default=None, max_length=500)

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.upper()
        if value not in VALID_CURRENCIES:
            raise ValueError("Unsupported currency")
        return value


class AccountStatusUpdate(BaseModel):
    is_active: bool


class AccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    account_type: str
    initial_amount: Decimal
    currency: str
    icon: str
    color_id: int | None
    color: ColorOption | None = None
    description: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    deactivated_at: datetime | None = None


class AccountTypeOption(BaseModel):
    label: str
    value: str
    icon: str


class CurrencyOption(BaseModel):
    code: str
    name: str
    symbol: str


class AccountListResponse(BaseModel):
    active_count: int
    inactive_count: int
    active_accounts: list[AccountResponse]
    inactive_accounts: list[AccountResponse]
    colors: list[ColorOption]
    account_types: list[AccountTypeOption]
    currencies: list[CurrencyOption]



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


class CategoryListResponse(BaseModel):
    categories: list[CategoryResponse]
    colors: list[ColorPaletteResponse]
    category_types: list[dict[str, str]]
    active_expense_count: int
    active_income_count: int
    inactive_expense_count: int
    inactive_income_count: int




# BUDGET SCHEMAS

class BudgetCategoryCreate(BaseModel):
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
    categories: list[BudgetCategoryCreate] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("End date cannot be before start date")

        if (self.end_date - self.start_date).days >= 366:
            raise ValueError("Budget period cannot exceed 366 days")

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
    categories: list[BudgetCategoryCreate] | None = None


class BudgetStatusUpdate(BaseModel):
    is_active: bool

class BudgetTimelineMonth(BaseModel):
    month: int
    label: str
    budget_count: int
    active_count: int
    inactive_count: int
    closed_count: int

class BudgetCategoryDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category_type: CategoryType
    icon: str | None
    color_id: int | None
    color: ColorOption | None = None
    parent_id: int | None
    description: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

class BudgetCategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    category_id: int
    category: BudgetCategoryDetailResponse
    allocated_amount: Decimal
    spent_amount: Decimal | None


class BudgetResponse(BaseModel):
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
    categories: list[BudgetCategoryResponse] = Field(default_factory=list)


class BudgetListResponse(BaseModel):
    year: int
    selected_month: int | None
    timeline: list[BudgetTimelineMonth]
    budgets: list[BudgetResponse]
    active_count: int
    inactive_count: int
    closed_count: int
