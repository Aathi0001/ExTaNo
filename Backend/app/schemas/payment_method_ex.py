
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class PaymentMethodCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    method_type: str = Field(min_length=1, max_length=30)
    account_id: int | None = None
    description: str | None = None


class PaymentMethodUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    method_type: str | None = Field(default=None, min_length=1, max_length=30)
    account_id: int | None = None
    description: str | None = None


class PaymentMethodStatusUpdate(BaseModel):
    is_active: bool


class PaymentMethodResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    method_type: str
    account_id: int | None
    account_name: str | None
    description: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
