from models import TransactionSuggestion
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from exceptions import DuplicateTransactionError
from sqlalchemy import func

MIN_REVIEWED = 30


def transaction_suggestion_list(db: Session, status, limit: int = 100):
    statement = (
        select(TransactionSuggestion)
        .where(TransactionSuggestion.status == status)
        .order_by(TransactionSuggestion.created_at)
        .limit(limit)
    )
    result = db.execute(statement)
    suggestion_list = result.scalars().all()
    return suggestion_list


def get_suggestion(db: Session, suggestion_id: int):
    statement = (
        select(TransactionSuggestion)
        .where(TransactionSuggestion.id == suggestion_id)
        .with_for_update()
    )  # to lock the row

    result = db.execute(statement)
    suggestion = result.scalar_one_or_none()
    return suggestion


def find_duplicate(
    db: Session, description, transaction_date, amount, account_reference
):
    statement = select(TransactionSuggestion).where(
        TransactionSuggestion.description == description,
        TransactionSuggestion.transaction_date == transaction_date,
        TransactionSuggestion.amount == amount,
        TransactionSuggestion.account_reference == account_reference,
    )
    result = db.execute(statement)
    suggestion = result.scalar_one_or_none()
    return suggestion


def save_suggestion(
    db: Session, description, transaction_date, amount, account_reference, result
):
    if result["source"] in ["rule", "AI", "fake"]:
        status = "pending"
        suggested_category = result["category"]
    elif result["source"] == "ai_error":
        status = "ai_failed"
        suggested_category = None
    else:
        raise ValueError(f"Invalid source: {result['source']}")

    suggestion = TransactionSuggestion(
        description=description,
        reason=result["reason"],
        source=result["source"],
        status=status,
        suggested_category=suggested_category,
        transaction_date=transaction_date,
        amount=amount,
        account_reference=account_reference,
    )
    try:
        db.add(suggestion)
        db.commit()
        db.refresh(suggestion)
        suggestion_id = suggestion.id
        return suggestion_id
    except IntegrityError as error:
        db.rollback()
        if error.orig.pgcode == "23505":
            raise DuplicateTransactionError(
                f"Transaction {description} already exists"
            ) from error
        else:
            raise


def get_accuracy_report(db: Session):
    statement = (
        select(
            TransactionSuggestion.source,
            func.count().label("reviewed"),
            func.count()
            .filter(TransactionSuggestion.status == "approved")
            .label("approved_count"),
        )
        .where(TransactionSuggestion.status.in_(["approved", "corrected"]))
        .group_by(TransactionSuggestion.source)
        .order_by(TransactionSuggestion.source)
    )
    result = db.execute(statement)
    rows = result.all()

    report = []
    for row in rows:
        report.append(
            {
                "source": row.source,
                "reviewed": row.reviewed,
                "approved": row.approved_count,
                "accuracy": round(row.approved_count / row.reviewed * 100, 1),
                "enough_data": row.reviewed >= MIN_REVIEWED,
            }
        )
    return report
