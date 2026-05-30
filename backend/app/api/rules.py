from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.category import Category
from app.models.user_rule import UserRule
from app.schemas.rule import RuleOut, RuleCreateRequest, RuleUpdateRequest

router = APIRouter()


@router.get("/rules", response_model=list[RuleOut])
def list_rules(db: Session = Depends(get_db)):
    return db.query(UserRule).order_by(UserRule.priority.desc()).all()


@router.post("/rules", response_model=RuleOut, status_code=201)
def create_rule(body: RuleCreateRequest, db: Session = Depends(get_db)):
    cat = db.query(Category).filter(Category.id == body.category_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
    rule = UserRule(
        rule_name=body.rule_name,
        match_field=body.match_field,
        match_value=body.match_value,
        category_id=body.category_id,
        priority=body.priority,
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return rule


@router.patch("/rules/{rule_id}", response_model=RuleOut)
def update_rule(rule_id: str, body: RuleUpdateRequest, db: Session = Depends(get_db)):
    rule = db.query(UserRule).filter(UserRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    if body.is_active is not None:
        rule.is_active = body.is_active
    if body.priority is not None:
        rule.priority = body.priority
    db.commit()
    db.refresh(rule)
    return rule


@router.delete("/rules/{rule_id}", status_code=204)
def delete_rule(rule_id: str, db: Session = Depends(get_db)):
    rule = db.query(UserRule).filter(UserRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")
    db.delete(rule)
    db.commit()
