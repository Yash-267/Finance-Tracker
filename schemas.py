from pydantic import BaseModel, Field, field_validator
from typing import Optional, Literal
from datetime import datetime, timezone

from category_names import normalize_category


class CategorizedCreate(BaseModel):
    category: str = Field(min_length=1, max_length=225)

    @field_validator("category", mode="before")
    @classmethod
    def standardize_category(cls, value):
        return normalize_category(value) if isinstance(value, str) else value


class TransactionCreate(CategorizedCreate):
    amount: float = Field(gt=0)
    type: Literal["income", "expense"]
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class RecurringTransactionCreate(CategorizedCreate):
    amount: float = Field(gt=0)
    type: Literal["income", "expense"]
    description: str
    frequency: Literal["daily", "monthly", "weekly", "yearly"]
    start_date: datetime

class GroupCreate(BaseModel):
    name: str = Field(min_length=1)

class GroupMemberAdd(BaseModel):
    email: str  

class ExpenseShareInput(BaseModel):
    user_id: int
    amount: float = Field(gt=0)

class SettlementCreate(BaseModel):
    paid_to: int
    amount: float = Field(gt=0)

class BudgetCreate(CategorizedCreate):
    monthly_limit: float = Field(gt=0)

class BudgetUpdate(BaseModel):
    monthly_limit: float = Field(gt=0)

class GroupExpenseCreate(BaseModel):
    amount: float = Field(gt=0)
    description: str = Field(min_length=1)
    split_type: Literal["equal", "custom"]
    participant_ids: Optional[list[int]] = None
    custom_shares: Optional[list[ExpenseShareInput]] = None
    paid_by: Optional[int] = None  # defaults to the logged-in user if omitted
