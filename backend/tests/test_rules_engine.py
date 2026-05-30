import pytest
from unittest.mock import MagicMock
from app.services.rules_engine import categorize, matches_rule


def make_rule(match_field, match_value, category_id="cat-food-001", priority=100, is_active=True):
    rule = MagicMock()
    rule.match_field = match_field
    rule.match_value = match_value
    rule.category_id = category_id
    rule.priority = priority
    rule.is_active = is_active
    return rule


def test_user_rule_description_contains_wins():
    rule = make_rule("description_contains", "ZOMATO", category_id="cat-001")
    result = categorize("ZOMATO UPI", 345.0, [rule])
    assert result["category_id"] == "cat-001"
    assert result["confidence"] == 95


def test_user_rule_description_regex():
    rule = make_rule("description_regex", r"SWIGGY\s+INST", category_id="cat-002")
    result = categorize("SWIGGY INST ORDER 123", 890.5, [rule])
    assert result["category_id"] == "cat-002"


def test_user_rule_amount_equals():
    rule = make_rule("amount_equals", "10000.00", category_id="cat-sip")
    result = categorize("MF PURCHASE", 10000.00, [rule])
    assert result["category_id"] == "cat-sip"


def test_inactive_rule_ignored():
    rule = make_rule("description_contains", "ZOMATO", is_active=False)
    result = categorize("ZOMATO UPI", 345.0, [rule])
    # Falls back to system categorization, not the inactive rule
    assert "category_name" in result
    assert result.get("user_rule_id") is None


def test_higher_priority_rule_wins():
    low_rule = make_rule("description_contains", "SWIGGY", category_id="cat-low", priority=50)
    high_rule = make_rule("description_contains", "SWIGGY", category_id="cat-high", priority=100)
    result = categorize("SWIGGY ORDER", 300.0, [low_rule, high_rule])
    assert result["category_id"] == "cat-high"


def test_no_rules_falls_back_to_system():
    result = categorize("SALARY CREDIT", 150000.0, [])
    assert "category_name" in result
    assert result["category_name"] == "Income / Salary"


def test_matches_rule_case_insensitive():
    rule = make_rule("description_contains", "zomato")
    assert matches_rule(rule, "ZOMATO UPI PAYMENT", 100.0) is True
