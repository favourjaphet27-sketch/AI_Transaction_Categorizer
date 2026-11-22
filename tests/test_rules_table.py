import pytest
from rules import categorize_with_rules


@pytest.mark.parametrize(
    "description, expected_category",
    [
        ("UBER EATS ORDER", "Food"),
        ("KFC", "Food"),
        ("POS PURCHASE KFC 12/10", "Food"),
        ("UBER TRIP", "Transportation"),
        ("UBER*TRIP HELP.UBER.COM", "Transportation"),
        ("BOLT RIDE 14 OCT", "Transportation"),
    ],
)
def test_rules_assigns_category(description, expected_category):
    result = categorize_with_rules(description)

    assert result["category"] == expected_category


@pytest.mark.parametrize(
    "description", ["BOLTON HARDWARE", "UBERLIGHT", "ACME SERVICES"]
)
def test_rules_return_none(description):
    result = categorize_with_rules(description)

    assert result is None
