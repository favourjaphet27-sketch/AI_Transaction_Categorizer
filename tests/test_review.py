import pytest
from datetime import date
from decimal import Decimal

from models import TransactionSuggestion
from service import approve_suggestion_service, correct_suggestion_service
from exceptions import SuggestionNotFoundError, SuggestionNotReviewableError
from schemas import SuggestionCorrectionRequest
from repository import get_accuracy_report
import repository


def make_suggestion(db, **overrides):
    values = dict(
        description="TEST SHOP",
        transaction_date=date(2026, 10, 20),
        amount=Decimal("100.00"),
        account_reference="4417",
        reason="test",
        source="rule",
        status="pending",
        suggested_category="Food",
    )
    values.update(overrides)
    suggestion = TransactionSuggestion(**values)
    db.add(suggestion)
    db.commit()
    db.refresh(suggestion)
    return suggestion


def test_approve_pending_suggestion(db):
    suggestion = make_suggestion(db)

    result = approve_suggestion_service(db, suggestion.id)

    assert result.status == "approved"
    assert result.final_category == "Food"
    assert result.suggested_category == "Food"
    assert result.reviewed_at is not None


def test_cannot_approve_twice(db):
    suggestion = make_suggestion(db)
    approve_suggestion_service(db, suggestion.id)  # first approval works

    with pytest.raises(SuggestionNotReviewableError):
        approve_suggestion_service(db, suggestion.id)  # second one fails


def test_correct_pending_to_different_category(db):
    suggestion = make_suggestion(db, suggested_category="Food")
    body = SuggestionCorrectionRequest(final_category="Shopping")

    result = correct_suggestion_service(db, suggestion.id, body)

    assert result.status == "corrected"
    assert result.final_category == "Shopping"
    assert result.suggested_category == "Food"
    assert result.reviewed_at is not None


def test_approve_missing_suggestion(db):
    with pytest.raises(SuggestionNotFoundError):
        approve_suggestion_service(db, 999999)


def test_get_accuracy_report(db):
    make_suggestion(
        db, description="A1", status="approved", final_category="Food", source="AI"
    )
    make_suggestion(db, description="A2", status="approved", final_category="Food")
    make_suggestion(db, description="A3", status="approved", final_category="Food")
    make_suggestion(
        db, description="A4", status="corrected", final_category="Shopping", source="AI"
    )

    report = get_accuracy_report(db)

    assert report == [
        {
            "source": "AI",
            "reviewed": 2,
            "approved": 1,
            "accuracy": 50.0,
            "enough_data": False,
        },
        {
            "source": "rule",
            "reviewed": 2,
            "approved": 2,
            "accuracy": 100.0,
            "enough_data": False,
        },
    ]


def test_get_accuracy_report_with_no_approved_or_corrected(db):
    make_suggestion(
        db,
        description="B1",
        status="ai_failed",
        suggested_category=None,
        source="ai_error",
    )
    make_suggestion(db, description="B2", status="pending", source="rule")

    report = get_accuracy_report(db)

    assert report == []


def test_enough_data_flag(db, monkeypatch):
    monkeypatch.setattr(repository, "MIN_REVIEWED", 2)
    make_suggestion(db, description="C1", status="approved", final_category="Food")
    make_suggestion(db, description="C2", status="approved", final_category="Food")

    report = get_accuracy_report(db)

    assert report[0]["enough_data"] is True
