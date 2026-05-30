import re
from typing import Optional

# Each entry: (compiled_regex, category_name, confidence_score)
# More specific patterns first — Swiggy Instamart (grocery) before Swiggy (food).
CATEGORY_PATTERNS: list[tuple[re.Pattern, str, int]] = [
    # Investments
    (re.compile(r'COIN\b|KUVERA|ZERODHA|GROWW|UPSTOX|MUTUAL.FUND|SIP\b|MF\b|MIRAE|HDFC.?MUTUAL|SBI.?MUTUAL|AXIS.?MUTUAL|NIPPON', re.I), "Investment (Coin)", 90),
    # Loan / EMI
    (re.compile(r'ECS.?HDFC|HDFC.?LOAN|EMI\b|BAJAJ.FIN|KOTAK.LOAN', re.I), "Loan (HDFC)", 90),
    # Credit card payment
    (re.compile(r'CRED\b|CREDIT.CARD.PAYMENT|CC.?PAYMENT|AMEX.PAYMENT', re.I), "Credit Card (Cred)", 90),
    # Grocery (before food — Swiggy Instamart is grocery, not food delivery)
    (re.compile(r'SWIGGY.INST|BLINKIT|BIGBASKET|ZEPTO|DMART|RELIANCE.FRESH|NATURE.?S.BASKET|GROFERS', re.I), "Grocery", 85),
    # OTT / entertainment subscriptions
    (re.compile(r'NETFLIX|SPOTIFY|HOTSTAR|AMAZON.PRIME|PRIME.VIDEO|YOUTUBE.PREMIUM|APPLE.ONE|SONY.?LIV|ZEE5|MXPLAYER', re.I), "Food & Entertainment", 85),
    # Food & restaurants
    (re.compile(r'ZOMATO|SWIGGY|DOMINO|PIZZA|BURGER|MCDONALD|KFC|RESTAURANT|CAFE|BISTRO|EATERY', re.I), "Food & Entertainment", 80),
    # Salary / income
    (re.compile(r'SALARY|PAYROLL|TCS.?LTD|INFOSYS|WIPRO|HCL.TECH|ACCENTURE|COGNIZANT', re.I), "Income / Salary", 90),
    # Refund / cashback
    (re.compile(r'REFUND|CASHBACK|REVERSAL|CR.ADJ|CREDIT.ADJUSTMENT|NEFT.RETURN', re.I), "Refund / Cashback", 85),
    # Fuel
    (re.compile(r'PETROL|DIESEL|IOCL|BPCL|HPCL|HP.PETRO|INDIAN.OIL|BHARAT.PETRO', re.I), "Fuel", 85),
    # House / utilities
    (re.compile(r'RENT\b|BESCOM|ELECTRICITY|WATER.BILL|GAS\b|BROADBAND|AIRTEL|BSNL|JIO\b|MAINTENANCE|SOCIETY', re.I), "House Expense", 80),
    # Medical — no dedicated V0.1 category; use Other
    (re.compile(r'APOLLO|PHARMEASY|TATA.1MG|MEDPLUS|FORTIS|MANIPAL|HOSPITAL|CLINIC|PHARMACY', re.I), "Other", 65),
    # Transport — no dedicated V0.1 category; use Other
    (re.compile(r'UBER\b|OLA.CABS|RAPIDO|IRCTC|REDBUS|MAKEMYTRIP|GOIBIBO|METRO\b', re.I), "Other", 60),
]

_DEFAULT_CATEGORY = "Other"
_DEFAULT_CONFIDENCE = 40


def categorize(description: str) -> tuple[str, int]:
    """
    Returns (category_name, confidence_score).
    Tries patterns in order; returns the first match.
    Falls back to ("Other", 40) if nothing matches.
    """
    if not description:
        return _DEFAULT_CATEGORY, _DEFAULT_CONFIDENCE
    for pattern, category, confidence in CATEGORY_PATTERNS:
        if pattern.search(description):
            return category, confidence
    return _DEFAULT_CATEGORY, _DEFAULT_CONFIDENCE
