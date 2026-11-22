from datetime import datetime, date
from decimal import Decimal
from sqlalchemy import (
    DateTime,
    TEXT,
    Numeric,
    Date,
    func,
    CheckConstraint,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from typing import get_args
from categories import Category

values = get_args(Category)
sql_list = ", ".join(f"'{v}'" for v in values)


class Base(DeclarativeBase):
    pass


class TransactionSuggestion(Base):
    __tablename__ = "transaction_suggestions"

    id: Mapped[int] = mapped_column(primary_key=True)
    description: Mapped[str] = mapped_column(nullable=False)
    suggested_category: Mapped[str | None] = mapped_column(TEXT)
    reason: Mapped[str] = mapped_column(TEXT, nullable=False)
    source: Mapped[str] = mapped_column(TEXT, nullable=False)
    status: Mapped[str] = mapped_column(TEXT, nullable=False, server_default="pending")
    final_category: Mapped[str | None] = mapped_column(TEXT)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    transaction_date: Mapped[date] = mapped_column(Date, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    account_reference: Mapped[str] = mapped_column(TEXT, nullable=False)

    __table_args__ = (
        CheckConstraint(
            "source IN ('rule', 'AI', 'ai_error', 'fake')",
            name="ck_suggestion_source",
        ),
        CheckConstraint(
            "status IN ('pending', 'approved', 'corrected','ai_failed', 'manual')",
            name="ck_suggestion_status",
        ),
        CheckConstraint(
            f"final_category IS NULL OR final_category IN ({sql_list})",
            name="ck_suggestion_final_category",
        ),
        CheckConstraint(
            f"suggested_category IS NULL OR suggested_category IN ({sql_list})",
            name="ck_suggestion_suggested_category",
        ),
        CheckConstraint(
            "(status IN ('ai_failed', 'manual') AND suggested_category IS NULL) OR (status NOT IN ('ai_failed', 'manual') AND suggested_category IS NOT NULL)",
            name="ck_suggestion_failed_has_no_suggestion",
        ),
        UniqueConstraint(
            "description",
            "transaction_date",
            "amount",
            "account_reference",
            name="uq_suggestion_transaction",
        ),
    )
