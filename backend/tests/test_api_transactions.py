from unittest.mock import patch
from datetime import date
from decimal import Decimal

FAKE_PARSED = [
    {"date": date(2026, 2, 4), "description": "ZOMATO UPI", "amount": Decimal("345.00"),
     "type": "D", "balance": Decimal("48655.00"),
     "hash": "a" * 64},
    {"date": date(2026, 2, 5), "description": "SALARY CREDIT", "amount": Decimal("150000.00"),
     "type": "C", "balance": Decimal("198655.00"),
     "hash": "b" * 64},
]


def _upload(client):
    with patch("app.api.upload.hsbc_parser.parse_pdf", return_value=FAKE_PARSED):
        client.post("/api/v1/statements/upload",
                    files={"file": ("jan.pdf", b"%PDF fake", "application/pdf")})


def test_list_transactions_empty(client):
    resp = client.get("/api/v1/transactions")
    assert resp.status_code == 200
    assert resp.json()["items"] == []
    assert resp.json()["total"] == 0


def test_list_transactions_after_upload(client):
    _upload(client)
    resp = client.get("/api/v1/transactions?per_page=10")
    assert resp.status_code == 200
    assert resp.json()["total"] == 2


def test_filter_by_type_debit(client):
    _upload(client)
    resp = client.get("/api/v1/transactions?type=D")
    items = resp.json()["items"]
    assert all(t["transaction_type"] == "D" for t in items)


def test_filter_by_search(client):
    _upload(client)
    resp = client.get("/api/v1/transactions?search=ZOMATO")
    assert resp.json()["total"] == 1
    assert resp.json()["items"][0]["description"] == "ZOMATO UPI"


def test_update_category(client):
    _upload(client)
    txns = client.get("/api/v1/transactions").json()["items"]
    txn_id = txns[0]["id"]
    cats = client.get("/api/v1/categories").json()
    food_id = next(c["id"] for c in cats if c["name"] == "Food & Entertainment")

    resp = client.patch(f"/api/v1/transactions/{txn_id}/category",
                        json={"category_id": food_id})
    assert resp.status_code == 200

    updated = client.get("/api/v1/transactions").json()["items"]
    match = next(t for t in updated if t["id"] == txn_id)
    assert match["category_id"] == food_id
    assert match["user_verified"] is True


def test_update_category_with_rule_creation(client):
    _upload(client)
    txns = client.get("/api/v1/transactions").json()["items"]
    txn_id = next(t["id"] for t in txns if t["description"] == "ZOMATO UPI")
    cats = client.get("/api/v1/categories").json()
    food_id = next(c["id"] for c in cats if c["name"] == "Food & Entertainment")

    client.patch(f"/api/v1/transactions/{txn_id}/category",
                 json={"category_id": food_id, "create_rule": True})

    rules_resp = client.get("/api/v1/rules").json()
    assert len(rules_resp) == 1
    assert rules_resp[0]["match_value"] == "ZOMATO UPI"
