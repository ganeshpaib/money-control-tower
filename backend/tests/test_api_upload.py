import pytest
from unittest.mock import patch
from datetime import date
from decimal import Decimal

FAKE_PARSED = [
    {
        "date": date(2026, 2, 4),
        "description": "ZOMATO UPI",
        "amount": Decimal("345.00"),
        "type": "D",
        "balance": Decimal("48655.00"),
        "hash": "abc123def456abc123def456abc123def456abc123def456abc123def456abc1",
    },
    {
        "date": date(2026, 2, 5),
        "description": "SALARY TRANSFER",
        "amount": Decimal("150000.00"),
        "type": "C",
        "balance": Decimal("198655.00"),
        "hash": "def456ghi789def456ghi789def456ghi789def456ghi789def456ghi789def4",
    },
]


def test_upload_non_pdf_rejected(client):
    resp = client.post(
        "/api/v1/statements/upload",
        files={"file": ("statement.csv", b"date,amount", "text/csv")},
    )
    assert resp.status_code == 400


def test_upload_pdf_success(client):
    with patch("app.api.upload.hsbc_parser.parse_pdf", return_value=FAKE_PARSED):
        resp = client.post(
            "/api/v1/statements/upload",
            files={"file": ("jan2026.pdf", b"%PDF-1.4 fake content", "application/pdf")},
        )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "processed"
    assert body["transactions_imported"] == 2
    assert body["transactions_skipped_duplicate"] == 0
    assert body["date_range"]["start"] == "2026-02-04"
    assert body["date_range"]["end"] == "2026-02-05"


def test_upload_duplicate_skipped(client):
    # First upload
    with patch("app.api.upload.hsbc_parser.parse_pdf", return_value=FAKE_PARSED):
        client.post(
            "/api/v1/statements/upload",
            files={"file": ("jan2026.pdf", b"%PDF-1.4 fake", "application/pdf")},
        )
    # Second upload with same data
    with patch("app.api.upload.hsbc_parser.parse_pdf", return_value=FAKE_PARSED):
        resp = client.post(
            "/api/v1/statements/upload",
            files={"file": ("jan2026.pdf", b"%PDF-1.4 fake", "application/pdf")},
        )
    assert resp.json()["transactions_skipped_duplicate"] == 2
    assert resp.json()["transactions_imported"] == 0


def test_upload_no_transactions_returns_422(client):
    with patch("app.api.upload.hsbc_parser.parse_pdf", return_value=[]):
        resp = client.post(
            "/api/v1/statements/upload",
            files={"file": ("empty.pdf", b"%PDF-1.4", "application/pdf")},
        )
    assert resp.status_code == 422


def test_upload_parse_error_returns_422(client):
    with patch("app.api.upload.hsbc_parser.parse_pdf", side_effect=Exception("password protected")):
        resp = client.post(
            "/api/v1/statements/upload",
            files={"file": ("bad.pdf", b"%PDF-1.4", "application/pdf")},
        )
    assert resp.status_code == 422


def test_list_uploads_empty(client):
    resp = client.get("/api/v1/statements/uploads")
    assert resp.status_code == 200
    assert resp.json() == []


def test_list_uploads_after_upload(client):
    with patch("app.api.upload.hsbc_parser.parse_pdf", return_value=FAKE_PARSED):
        client.post(
            "/api/v1/statements/upload",
            files={"file": ("jan2026.pdf", b"%PDF-1.4 fake", "application/pdf")},
        )
    resp = client.get("/api/v1/statements/uploads")
    assert resp.status_code == 200
    assert len(resp.json()) == 1
    assert resp.json()[0]["status"] == "processed"
