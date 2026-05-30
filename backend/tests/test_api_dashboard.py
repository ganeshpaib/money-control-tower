from unittest.mock import patch


MOCK_DASHBOARD = {
    "month": "2026-02",
    "total_income": 150000.0,
    "total_expenses": 45000.0,
    "total_investments": 25000.0,
    "net_savings": 80000.0,
    "savings_rate": 53.3,
    "opening_balance": 48655.0,
    "closing_balance": 198655.0,
    "by_category": [{"category": "Food & Entertainment", "amount": 12000.0, "count": 10}],
    "top_payees": [{"description": "ZOMATO", "amount": 4500.0, "count": 1}],
    "balance_trend": [{"date": "2026-02-04", "balance": 48655.0}],
}


def test_monthly_dashboard(client):
    with patch(
        "app.api.dashboard.get_monthly_dashboard",
        return_value=MOCK_DASHBOARD,
    ):
        resp = client.get("/api/v1/dashboard/monthly?month=2026-02")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_income"] == 150000.0
    assert body["savings_rate"] == 53.3


def test_dashboard_invalid_month(client):
    resp = client.get("/api/v1/dashboard/monthly?month=not-a-month")
    assert resp.status_code == 422
