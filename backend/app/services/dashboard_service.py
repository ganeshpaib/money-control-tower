from datetime import date
from decimal import Decimal
from sqlalchemy.orm import Session
from app.models.transaction import Transaction
from app.models.category import Category

_INCOME_CATS = {"Income / Salary", "Refund / Cashback"}
_INVEST_CATS = {"Investment (Coin)"}
_EXCLUDE_FROM_EXPENSE = _INCOME_CATS | _INVEST_CATS | {"Loan (HDFC)", "Credit Card (Cred)"}


def get_monthly_dashboard(db: Session, month: str) -> dict:
    """
    month: "YYYY-MM"
    Returns dashboard dict matching DashboardResponse schema.
    """
    year, m = map(int, month.split("-"))
    start = date(year, m, 1)
    end = date(year + 1, 1, 1) if m == 12 else date(year, m + 1, 1)

    rows = (
        db.query(Transaction, Category.name.label("cat_name"))
        .join(Category, Transaction.category_id == Category.id, isouter=True)
        .filter(
            Transaction.transaction_date >= start,
            Transaction.transaction_date < end,
        )
        .order_by(Transaction.transaction_date.asc())
        .all()
    )

    total_income = Decimal("0")
    total_expenses = Decimal("0")
    total_investments = Decimal("0")
    cat_totals: dict[str, Decimal] = {}
    cat_counts: dict[str, int] = {}
    payee_totals: dict[str, Decimal] = {}
    payee_counts: dict[str, int] = {}
    balance_trend: list[dict] = []

    for txn, cat_name in rows:
        cat = cat_name or "Other"

        if txn.transaction_type == "C":
            if cat in _INCOME_CATS:
                total_income += txn.amount
            elif cat in _INVEST_CATS:
                # Credit investment (e.g. mutual fund redemption) — intentionally not counted in any total for now
                pass
        else:
            if cat in _INVEST_CATS:
                total_investments += txn.amount
            elif cat not in _EXCLUDE_FROM_EXPENSE:
                total_expenses += txn.amount
                cat_totals[cat] = cat_totals.get(cat, Decimal("0")) + txn.amount
                cat_counts[cat] = cat_counts.get(cat, 0) + 1
                payee_totals[txn.description] = (
                    payee_totals.get(txn.description, Decimal("0")) + txn.amount
                )
                payee_counts[txn.description] = payee_counts.get(txn.description, 0) + 1

        if txn.balance is not None:
            balance_trend.append(
                {"date": txn.transaction_date.isoformat(), "balance": float(txn.balance)}
            )

    net_savings = total_income - total_expenses - total_investments
    savings_rate = (
        float(net_savings / total_income * 100)
        if total_income > 0
        else 0.0
    )

    return {
        "month": month,
        "total_income": float(total_income),
        "total_expenses": float(total_expenses),
        "total_investments": float(total_investments),
        "net_savings": float(net_savings),
        "savings_rate": round(savings_rate, 1),
        "opening_balance": balance_trend[0]["balance"] if balance_trend else 0.0,
        "closing_balance": balance_trend[-1]["balance"] if balance_trend else 0.0,
        "by_category": [
            {"category": cat, "amount": float(amt), "count": cat_counts[cat]}
            for cat, amt in sorted(cat_totals.items(), key=lambda x: x[1], reverse=True)
        ],
        "top_payees": sorted(
            [{"description": d, "amount": float(a), "count": payee_counts[d]}
             for d, a in payee_totals.items()],
            key=lambda x: x["amount"],
            reverse=True,
        )[:10],
        "balance_trend": balance_trend,
    }
