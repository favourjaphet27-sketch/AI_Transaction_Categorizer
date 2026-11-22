from pydantic import BaseModel
from datetime import date, datetime
from decimal import Decimal
from pydantic import ConfigDict, Field, field_validator
from categories import Category


class TransactionResult(BaseModel):
    category: Category
    reason: str


class TransactionSuggestionResponse(BaseModel):
    id: int
    description: str
    transaction_date: date
    amount: Decimal
    suggested_category: str | None
    reason: str
    source: str
    status: str
    model_config = ConfigDict(from_attributes=True)
    final_category: str | None
    reviewed_at: datetime | None


class SuggestionCorrectionRequest(BaseModel):
    final_category: Category


class TransactionSuggestionRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    description: str = Field(min_length=1, max_length=255)
    transaction_date: date
    amount: Decimal = Field(max_digits=14, decimal_places=2)
    account_reference: str = Field(min_length=1, max_length=100)

    @field_validator("amount")
    @classmethod
    def amount_not_zero(cls, value):
        if value == 0:
            raise ValueError("amount cannot be zero")
        return value


class TransactionCreationResponse(BaseModel):
    id: int


class AccuracyReportResponse(BaseModel):
    source: str
    reviewed: int
    approved: int
    accuracy: float
    enough_data: bool
