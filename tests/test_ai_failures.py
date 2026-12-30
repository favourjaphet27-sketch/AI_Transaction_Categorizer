from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

import categorizer
from repository import get_suggestion
from service import process_transaction


def use_fake_ai(monkeypatch, reply=None, error=None):
    calls = []

    def fake_generate_content(**kwargs):
        calls.append(kwargs)
        if error:
            raise error
        return SimpleNamespace(text=reply)

    monkeypatch.setattr(
        categorizer.client.models, "generate_content", fake_generate_content
    )
    monkeypatch.setattr(categorizer.time, "sleep", lambda seconds: None)  # no waiting
    return calls


def run_transaction(db):
    result = process_transaction(
        db, "ACME SERVICES", date(2026, 10, 20), Decimal("100.00"), "4417"
    )
    return get_suggestion(db, result["id"])


@pytest.mark.parametrize(
    "reply, error",
    [
        (None, ConnectionError("network down")),
        ("", None),
        ("this is not JSON", None),
        ('{"category": "Bananas", "reason": "x"}', None),
    ],
)
def test_ai_failure_is_saved_for_review(db, monkeypatch, reply, error):
    calls = use_fake_ai(monkeypatch, reply, error)

    suggestion = run_transaction(db)

    assert suggestion.status == "ai_failed"
    assert suggestion.suggested_category is None
    assert len(calls) == categorizer.MAX_ATTEMPTS


def test_daily_limit_stops_after_one_call(db, monkeypatch):
    calls = use_fake_ai(monkeypatch, error=RuntimeError("quota PerDay exceeded"))

    suggestion = run_transaction(db)

    assert suggestion.status == "ai_failed"
    assert len(calls) == 1
