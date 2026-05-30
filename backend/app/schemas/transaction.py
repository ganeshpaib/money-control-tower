from pydantic import BaseModel, ConfigDict
from datetime import date
from decimal import Decimal


class TransactionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    transaction_date: date
    description: str
    amount: Decimal
    transaction_type: str
    balance: Decimal | None
    category_id: str | None
    category_name: str | None
    confidence_score: int
    user_verified: bool


class TransactionListResponse(BaseModel):
    items: list[TransactionOut]
    total: int
    page: int
    per_page: int


class CategoryUpdateRequest(BaseModel):
    category_id: str
    create_rule: bool = False
    apply_to_existing: bool = False
