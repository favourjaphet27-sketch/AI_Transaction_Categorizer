from rules import categorize_with_rules


def test_uber_trip_is_transportation():
    result = categorize_with_rules("UBER TRIP 8 OCT")

    assert result["category"] == "Transportation"
    assert result["source"] == "rule"


def test_netflix_is_entertainment():
    result = categorize_with_rules("NETFLIX.COM")

    assert result["category"] == "Entertainment"
    assert result["source"] == "rule"


def test_bolton_hardware_matches_no_rule():
    result = categorize_with_rules("BOLTON HARDWARE 500")

    assert result is None


def test_bolt_food_order_is_food():
    result = categorize_with_rules("BOLT FOOD ORDER 970")

    assert result["category"] == "Food"


def test_uber_trip_lowercase():
    result = categorize_with_rules("uber trip 9 OCT")

    assert result["category"] == "Transportation"
    assert result["source"] == "rule"
