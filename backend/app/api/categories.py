from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.category import Category
from app.models.transaction import Transaction
from app.schemas.category import CategoryOut, CategoryCreateRequest

router = APIRouter()


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.query(Category).order_by(Category.name).all()


@router.post("/categories", response_model=CategoryOut, status_code=201)
def create_category(body: CategoryCreateRequest, db: Session = Depends(get_db)):
    existing = db.query(Category).filter(Category.name == body.name).first()
    if existing:
        raise HTTPException(status_code=409, detail="Category already exists")
    cat = Category(name=body.name, color=body.color, is_system=False)
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


@router.delete("/categories/{cat_id}", status_code=204)
def delete_category(cat_id: str, db: Session = Depends(get_db)):
    from app.models.user_rule import UserRule

    cat = db.query(Category).filter(Category.id == cat_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    if cat.is_system:
        raise HTTPException(status_code=403, detail="Cannot delete system categories")

    other = db.query(Category).filter(Category.name == "Other").first()
    if other is None:
        raise HTTPException(status_code=500, detail="System 'Other' category missing; cannot safely delete")

    # reassign transactions
    db.query(Transaction).filter(Transaction.category_id == cat_id).update(
        {"category_id": other.id}
    )

    # reassign rules
    db.query(UserRule).filter(UserRule.category_id == cat_id).update(
        {"category_id": other.id}
    )

    db.delete(cat)
    db.commit()
