from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.transaction import Transaction
from app.models.category import Category
from app.models.user_rule import UserRule
from app.schemas.transaction import TransactionListResponse, TransactionOut, CategoryUpdateRequest

router = APIRouter()


@router.get("/transactions", response_model=TransactionListResponse)
def list_transactions(
    month: str | None = Query(None, description="YYYY-MM"),
    category_id: str | None = Query(None),
    transaction_type: str | None = Query(None, alias="type"),
    search: str | None = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    q = db.query(Transaction, Category.name.label("cat_name")).join(
        Category, Transaction.category_id == Category.id, isouter=True
    )

    if month:
        try:
            year, m = map(int, month.split("-"))
            from datetime import date
            start = date(year, m, 1)
            end = date(year + 1, 1, 1) if m == 12 else date(year, m + 1, 1)
            q = q.filter(Transaction.transaction_date >= start, Transaction.transaction_date < end)
        except ValueError:
            raise HTTPException(status_code=400, detail="month must be YYYY-MM")

    if category_id:
        q = q.filter(Transaction.category_id == category_id)

    if transaction_type in ("D", "C"):
        q = q.filter(Transaction.transaction_type == transaction_type)

    if search:
        escaped = search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        like = f"%{escaped}%"
        q = q.filter(Transaction.description.ilike(like, escape="\\"))

    total = q.count()

    rows = (
        q.order_by(Transaction.transaction_date.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    items = []
    for txn, cat_name in rows:
        items.append(
            TransactionOut(
                id=txn.id,
                transaction_date=txn.transaction_date,
                description=txn.description,
                amount=txn.amount,
                transaction_type=txn.transaction_type,
                balance=txn.balance,
                category_id=txn.category_id,
                category_name=cat_name,
                confidence_score=txn.confidence_score,
                user_verified=txn.user_verified,
            )
        )

    return TransactionListResponse(items=items, total=total, page=page, per_page=per_page)


@router.patch("/transactions/{txn_id}/category")
def update_category(
    txn_id: str,
    body: CategoryUpdateRequest,
    db: Session = Depends(get_db),
):
    txn = db.query(Transaction).filter(Transaction.id == txn_id).first()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")

    cat = db.query(Category).filter(Category.id == body.category_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")

    txn.category_id = body.category_id
    txn.user_verified = True

    if body.create_rule:
        rule = UserRule(
            rule_name=f"Auto: {txn.description[:50]}",
            match_field="description_contains",
            match_value=txn.description,
            category_id=body.category_id,
            priority=100,
        )
        db.add(rule)

        if body.apply_to_existing:
            db.query(Transaction).filter(
                Transaction.description == txn.description,
                Transaction.user_verified.is_(False),
            ).update({"category_id": body.category_id})

    db.commit()
    return {"status": "updated"}
