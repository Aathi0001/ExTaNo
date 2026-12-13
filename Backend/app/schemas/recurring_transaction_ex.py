
from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field


class RecurringTransactionCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    transaction_type: str = Field(min_length=1, max_length=20)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    category_id: int | None = None
    account_id: int
    payment_method_id: int | None = None
    frequency: str = Field(min_length=1, max_length=20)
    start_date: date
    end_date: date | None = None
    next_due_date: date
    description: str | None = None


class RecurringTransactionUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    transaction_type: str | None = Field(default=None, min_length=1, max_length=20)
    amount: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    category_id: int | None = None
    account_id: int | None = None
    payment_method_id: int | None = None
    frequency: str | None = Field(default=None, min_length=1, max_length=20)
    start_date: date | None = None
    end_date: date | None = None
    next_due_date: date | None = None
    description: str | None = None


class RecurringTransactionStatusUpdate(BaseModel):
    is_active: bool


class RecurringTransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    transaction_type: str
    amount: Decimal
    category_id: int | None
    category_name: str | None
    category_icon: str | None
    category_color: str | None
    account_id: int
    account_name: str
    payment_method_id: int | None
    payment_method_name: str | None
    frequency: str
    start_date: date
    end_date: date | None
    next_due_date: date
    description: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
