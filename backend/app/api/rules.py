# app/api/rules.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional, List

from database import SessionLocal
from models import Rule


router = APIRouter(
    prefix="/rules",
    tags=["Rules"]
)


# -----------------------------
# DATABASE DEPENDENCY
# -----------------------------

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -----------------------------
# PYDANTIC SCHEMAS
# -----------------------------

class RuleCreate(BaseModel):
    trigger: str = Field(..., example="temperature > 30")
    action: str = Field(..., example="telegram")


class RuleUpdate(BaseModel):
    trigger: Optional[str] = None
    action: Optional[str] = None


class RuleResponse(BaseModel):
    id: int
    trigger: str
    action: str

    class Config:
        from_attributes = True


# -----------------------------
# RULE ENDPOINTS
# -----------------------------

@router.post(
    "",
    response_model=RuleResponse,
    status_code=status.HTTP_201_CREATED
)
def create_rule(rule: RuleCreate, db: Session = Depends(get_db)):
    new_rule = Rule(
        trigger=rule.trigger,
        action=rule.action
    )

    db.add(new_rule)
    db.commit()
    db.refresh(new_rule)

    return new_rule


@router.get(
    "",
    response_model=List[RuleResponse]
)
def list_rules(db: Session = Depends(get_db)):
    return db.query(Rule).all()


@router.get(
    "/{rule_id}",
    response_model=RuleResponse
)
def get_rule(rule_id: int, db: Session = Depends(get_db)):
    rule = db.query(Rule).filter(Rule.id == rule_id).first()

    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kural bulunamadı"
        )

    return rule


@router.put(
    "/{rule_id}",
    response_model=RuleResponse
)
def update_rule(
    rule_id: int,
    updated_rule: RuleUpdate,
    db: Session = Depends(get_db)
):
    rule = db.query(Rule).filter(Rule.id == rule_id).first()

    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kural bulunamadı"
        )

    if updated_rule.trigger is not None:
        rule.trigger = updated_rule.trigger

    if updated_rule.action is not None:
        rule.action = updated_rule.action

    db.commit()
    db.refresh(rule)

    return rule


@router.delete(
    "/{rule_id}"
)
def delete_rule(rule_id: int, db: Session = Depends(get_db)):
    rule = db.query(Rule).filter(Rule.id == rule_id).first()

    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Kural bulunamadı"
        )

    db.delete(rule)
    db.commit()

    return {
        "message": "Kural silindi",
        "id": rule_id
    }