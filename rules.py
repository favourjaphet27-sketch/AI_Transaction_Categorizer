import re
from categories import Category
from typing import get_args

ALLOWED_CATEGORIES = set(get_args(Category))

RULES = [
    (r"\b(uber eats|bolt food)\b", "Food", "food delivery"),
    (r"\b(uber|bolt)\b", "Transportation", "ride-hailing merchant"),
    (r"\bnetflix\b", "Entertainment", "streaming subscription"),
    (r"\b(restaurant|kfc)\b", "Food", "restaurant or fast food"),
]  # a list of tuples, r tells python to treat backslashes literally, \b means whole word only


def check_rules():
    for pattern, category, label in RULES:
        if category not in ALLOWED_CATEGORIES:
            raise ValueError(f"Invalid category: {category}")


check_rules()


def categorize_with_rules(description):
    text = description.lower()
    for pattern, category, label in RULES:
        if re.search(pattern, text):
            return {
                "category": category,
                "reason": f"Matched rule: {label}",
                "source": "rule",
            }
    return None
