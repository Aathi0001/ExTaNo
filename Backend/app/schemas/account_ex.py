from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, field_validator


class AccountCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    account_type: str = Field(min_length=1, max_length=30)
    initial_amount: Decimal = Field(max_digits=12, decimal_places=2)
    currency: str = Field(default="INR", min_length=3, max_length=3)
    description: str | None = None

    @field_validator("currency")
    @classmethod
    def uppercase_currency(cls, v: str) -> str:
        return v.upper()


class AccountUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=100)
    account_type: str | None = Field(default=None, min_length=1, max_length=30)
    initial_amount: Decimal | None = Field(default=None, max_digits=12, decimal_places=2)
    currency: str | None = Field(default=None, min_length=3, max_length=3)
    description: str | None = None

    @field_validator("currency")
    @classmethod
    def uppercase_currency(cls, v: str | None) -> str | None:
        return v.upper() if v is not None else None

class AccountStatusUpdate(BaseModel):
    is_active: bool


class AccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    account_type: str
    initial_amount: Decimal
    currency: str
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
    symbol: str
    label: str


class AccountListResponse(BaseModel):
    active_count: int
    inactive_count: int
    accounts: list[AccountResponse]
    account_types: list[AccountTypeOption]
    currencies: list[CurrencyOption]
    
