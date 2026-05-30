import pytest
from app.services.categorization_service import categorize

def test_zomato_is_food():
    cat, confidence = categorize("ZOMATO UPI PAYMENT")
    assert cat == "Food & Entertainment"
    assert confidence >= 70

def test_swiggy_instamart_is_grocery():
    cat, confidence = categorize("SWIGGY INSTAMART ORDER")
    assert cat == "Grocery"
    assert confidence >= 70

def test_salary_is_income():
    cat, confidence = categorize("SALARY CREDIT JAN 2026")
    assert cat == "Income / Salary"
    assert confidence >= 70

def test_netflix_is_food_entertainment():
    cat, confidence = categorize("NETFLIX SUBSCRIPTION")
    assert cat == "Food & Entertainment"
    assert confidence >= 70

def test_zerodha_is_investment():
    cat, confidence = categorize("ZERODHA BROKING LTD")
    assert cat == "Investment (Coin)"
    assert confidence >= 70

def test_unknown_is_other():
    cat, confidence = categorize("XYZZY CORP LTD PAYMENT 9876")
    assert cat == "Other"
    assert confidence < 60

def test_refund_detected():
    cat, confidence = categorize("REFUND FROM AMAZON")
    assert cat == "Refund / Cashback"
    assert confidence >= 70

def test_electricity_is_house():
    cat, confidence = categorize("BESCOM ELECTRICITY BILL")
    assert cat == "House Expense"
    assert confidence >= 70
