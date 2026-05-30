import re
from app.services import categorization_service


def matches_rule(rule, description: str, amount: float) -> bool:
    """Check if a single rule matches the given transaction fields."""
    if not description:
        return False
    field = rule.match_field
    value = rule.match_value

    if field == "description_contains":
        return value.lower() in description.lower()
    elif field == "description_regex":
        try:
            return bool(re.search(value, description, re.IGNORECASE))
        except re.error:
            return False
    elif field == "amount_equals":
        try:
            return abs(float(value) - amount) < 0.01
        except ValueError:
            return False
    return False


def categorize(description: str, amount: float, user_rules: list) -> dict:
    """
    Apply categorization in priority order:
      1. Active user rules, sorted by priority DESC — first match wins.
      2. System patterns from categorization_service.
      3. Default "Other" (returned by categorization_service as fallback).

    Returns dict with keys:
      category_id: str | None  (set when user rule matched, None when system pattern matched)
      category_name: str | None  (set when system pattern matched, None when user rule matched)
      confidence: int
      user_rule_id: str | None
    """
    active_rules = sorted(
        (r for r in user_rules if r.is_active),
        key=lambda r: r.priority,
        reverse=True,
    )

    for rule in active_rules:
        if matches_rule(rule, description, amount):
            return {
                "category_id": rule.category_id,
                "category_name": None,
                "confidence": 95,
                "user_rule_id": rule.id,
            }

    category_name, confidence = categorization_service.categorize(description)
    return {
        "category_id": None,
        "category_name": category_name,
        "confidence": confidence,
        "user_rule_id": None,
    }
