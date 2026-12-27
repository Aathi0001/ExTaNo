from datetime import datetime
from pydantic import BaseModel, Field


class TransactionTagResponse(BaseModel):
    id: int
    name: str
    color: str | None = None


class TransactionSummaryResponse(BaseModel):
    month: int
    year: int
    total_received: float
    total_spent: float
    net_balance: float


class TransactionItemResponse(BaseModel):
    id: int
    title: str
    transaction_type: str  # "income" | "expense" | "transfer"
    amount: float
    category_id: int | None = None
    category_name: str | None = None
    category_icon: str | None = None
    category_color: str | None = None
    account_id: int
    account_name: str
    account_type: str
    to_account_id: int | None = None
    to_account_name: str | None = None
    payment_method_id: int | None = None
    payment_method_name: str | None = None
    recurring_transaction_id: int | None = None
    tags: list[TransactionTagResponse] = Field(default_factory=list)
    transaction_date: datetime
    description: str | None = None
    reference_number: str | None = None
    status: str


class TransactionListResponse(BaseModel):
    month: int
    year: int
    items: list[TransactionItemResponse]
    has_more: bool
    next_skip: int | None


class TransactionCreateRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)
    transaction_type: str  # "income" | "expense" | "transfer"
    amount: float = Field(..., gt=0)
    category_id: int | None = None
    account_id: int
    to_account_id: int | None = None  # required when transaction_type == "transfer"
    payment_method_id: int | None = None
    transaction_date: datetime
    description: str | None = None
    reference_number: str | None = None
    status: str = "completed"
    tag_ids: list[int] = Field(default_factory=list)


class TransactionUpdateRequest(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=150)
    transaction_type: str | None = None
    amount: float | None = Field(None, gt=0)
    category_id: int | None = None
    account_id: int | None = None
    to_account_id: int | None = None
    payment_method_id: int | None = None
    transaction_date: datetime | None = None
    description: str | None = None
    reference_number: str | None = None
    status: str | None = None
    tag_ids: list[int] | None = None