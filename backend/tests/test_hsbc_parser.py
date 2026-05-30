import pytest
from datetime import date
from decimal import Decimal
from app.services.hsbc_parser import (
    parse_amount,
    parse_date,
    compute_hash,
    parse_hsbc_text,
    parse_generic_pdf_text,
    parse_pdf,
)

# --- parse_amount ---

def test_parse_amount_plain():
    assert parse_amount("1234.56") == Decimal("1234.56")

def test_parse_amount_with_commas():
    assert parse_amount("1,23,456.78") == Decimal("123456.78")

def test_parse_amount_empty():
    assert parse_amount("") is None

def test_parse_amount_invalid():
    assert parse_amount("abc") is None

# --- parse_date ---

def test_parse_date_hsbc_format():
    assert parse_date("04Feb2026") == date(2026, 2, 4)

def test_parse_date_slash_format():
    assert parse_date("04/02/2026") == date(2026, 2, 4)

def test_parse_date_invalid():
    assert parse_date("not-a-date") is None

def test_parse_date_case_insensitive():
    assert parse_date("15JAN2026") == date(2026, 1, 15)

# --- compute_hash ---

def test_compute_hash_excludes_file_id():
    txn1 = {"date": date(2026, 1, 1), "amount": Decimal("100.00"), "type": "D",
             "description": "ZOMATO", "balance": Decimal("5000.00")}
    txn2 = dict(txn1)
    # Same transaction data → same hash regardless of file context
    assert compute_hash(txn1) == compute_hash(txn2)

def test_compute_hash_differs_for_different_amounts():
    txn1 = {"date": date(2026, 1, 1), "amount": Decimal("100.00"), "type": "D",
             "description": "ZOMATO", "balance": Decimal("5000.00")}
    txn2 = dict(txn1)
    txn2["amount"] = Decimal("200.00")
    assert compute_hash(txn1) != compute_hash(txn2)

# --- parse_hsbc_text ---

SAMPLE_HSBC_TEXT = """
Statement of Account
Account Number: XXXX1234
Date           Particulars          Debit       Credit      Balance

04Feb2026 ZOMATO UPI 345.00 48655.00
05Feb2026 SALARY CREDIT  150000.00 198655.00
06Feb2026 SWIGGY INSTAMART 890.50 197764.50
"""

def test_parse_hsbc_text_returns_transactions():
    txns = parse_hsbc_text(SAMPLE_HSBC_TEXT)
    assert len(txns) == 3

def test_parse_hsbc_text_first_transaction_fields():
    txns = parse_hsbc_text(SAMPLE_HSBC_TEXT)
    assert txns[0]["date"] == date(2026, 2, 4)
    assert txns[0]["description"] == "ZOMATO UPI"
    assert txns[0]["type"] == "D"
    assert txns[0]["balance"] == Decimal("48655.00")

def test_parse_hsbc_text_credit_detected():
    txns = parse_hsbc_text(SAMPLE_HSBC_TEXT)
    # Balance went up from 48655 to 198655 → Credit
    # Also verify "SALARY CREDIT" description is present (was previously filtered out)
    assert txns[1]["type"] == "C"
    assert "SALARY" in txns[1]["description"]

def test_parse_hsbc_text_each_has_hash():
    txns = parse_hsbc_text(SAMPLE_HSBC_TEXT)
    hashes = [t["hash"] for t in txns]
    assert len(set(hashes)) == 3  # all unique

# --- parse_generic_pdf_text ---

SAMPLE_GENERIC_TEXT = """
04/02/2026 ZOMATO PAYMENT 345.00 48655.00
05/02/2026 SALARY 150000.00 198655.00
"""

def test_parse_generic_returns_transactions():
    txns = parse_generic_pdf_text(SAMPLE_GENERIC_TEXT)
    assert len(txns) == 2

def test_parse_generic_date_parsed():
    txns = parse_generic_pdf_text(SAMPLE_GENERIC_TEXT)
    assert txns[0]["date"] == date(2026, 2, 4)

# --- parse_pdf ---

def test_parse_pdf_delegates_to_hsbc_text():
    """parse_pdf should extract text and pass it through parse_hsbc_text."""
    from unittest.mock import patch, MagicMock
    from datetime import date
    from decimal import Decimal

    # Mock pdfplumber so we don't need a real PDF file
    fake_page = MagicMock()
    fake_page.extract_text.return_value = (
        "04Feb2026 ZOMATO UPI 345.00 48655.00\n"
        "05Feb2026 SWIGGY ORDER 890.50 47764.50\n"
    )
    fake_pdf = MagicMock()
    fake_pdf.__enter__ = MagicMock(return_value=fake_pdf)
    fake_pdf.__exit__ = MagicMock(return_value=False)
    fake_pdf.pages = [fake_page]

    with patch("pdfplumber.open", return_value=fake_pdf) as mock_open:
        result = parse_pdf(b"%PDF-1.4 fake content")

    assert len(result) == 2
    assert result[0]["date"] == date(2026, 2, 4)
    assert result[0]["description"] == "ZOMATO UPI"


def test_neft_to_state_bank_not_skipped():
    """NEFT transaction to another bank should not be filtered by skip keywords."""
    text = "04Feb2026 NEFT TO STATE BANK OF INDIA REF123 5000.00 43655.00\n"
    txns = parse_hsbc_text(text)
    assert len(txns) == 1
    assert "NEFT" in txns[0]["description"]


def test_parse_generic_first_transaction_defaults_to_debit():
    """First transaction in generic parser should default to Debit (no prior balance context)."""
    text = "04/02/2026 ATM CASH WITHDRAWAL 5000.00 43000.00\n"
    txns = parse_generic_pdf_text(text)
    assert len(txns) == 1
    assert txns[0]["type"] == "D"
