from datetime import date
from decimal import Decimal
from db import SessionLocal
from repository import get_suggestion, find_duplicate, save_suggestion
from categorizer import categorize_transaction
from exceptions import DuplicateTransactionError
from sqlalchemy.orm import Session
from sqlalchemy import func
from exceptions import (
    SuggestionNotFoundError,
    SuggestionNotReviewableError,
    SuggestionUnchangedError,
)


def process_transaction(
    db: Session, description, transaction_date, amount, account_reference
):
    duplicate = find_duplicate(
        db, description, transaction_date, amount, account_reference
    )
    if duplicate is not None:
        raise DuplicateTransactionError(f"Transaction {description} already exists")
    result = categorize_transaction(description)
    suggestion_id = save_suggestion(
        db, description, transaction_date, amount, account_reference, result
    )
    return {"id": suggestion_id}


def approve_suggestion_service(db: Session, suggestion_id: int):
    suggestion = get_suggestion(db, suggestion_id)
    if suggestion is None:
        raise SuggestionNotFoundError(f"Suggestion {suggestion_id} not found")
    if suggestion.status != "pending":
        raise SuggestionNotReviewableError(
            f"Suggestion {suggestion_id} status is not pending"
        )

    suggestion.status = "approved"
    suggestion.final_category = suggestion.suggested_category
    suggestion.reviewed_at = func.now()
    try:
        db.commit()
        db.refresh(suggestion)
        return suggestion
    except Exception:
        db.rollback()
        raise


def correct_suggestion_service(db: Session, suggestion_id: int, body):
    suggestion = get_suggestion(db, suggestion_id)
    if suggestion is None:
        raise SuggestionNotFoundError(f"Suggestion {suggestion_id} not found")
    if suggestion.status not in ("pending", "ai_failed"):
        raise SuggestionNotReviewableError(
            f"Suggestion {suggestion_id} is not pending or ai_failed"
        )
    if body.final_category == suggestion.suggested_category:
        raise SuggestionUnchangedError(
            f"Suggestion {suggestion_id} already has category {body.final_category}"
        )

    if suggestion.status == "pending":
        new_status = "corrected"
    else:
        new_status = "manual"

    suggestion.status = new_status
    suggestion.final_category = body.final_category
    suggestion.reviewed_at = func.now()
    try:
        db.commit()
        db.refresh(suggestion)
        return suggestion
    except Exception:
        db.rollback()
        raise


if __name__ == "__main__":
    when = date(2026, 10, 21)
    fake_result = {"category": "Food", "reason": "test", "source": "fake"}

    with SessionLocal() as db:
        print(
            save_suggestion(
                db, "NET TEST", when, Decimal("700.00"), "4417", fake_result
            )
        )
        try:
            save_suggestion(
                db, "NET TEST", when, Decimal("700.00"), "4417", fake_result
            )
        except DuplicateTransactionError as error:
            print("Safety net worked:", error)

        # Proves the session still works after the failure:
        print(
            find_duplicate(db, "NET TEST", when, Decimal("700.00"), "4417") is not None
        )
