from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.models.models import User, Expense
from app.schemas.schemas import ExpenseCreate, ExpenseOut, ExpenseUpdate, CATEGORIES
from app.services.auth_service import get_current_user
from app.ai.anomaly import detect_anomaly

router = APIRouter()


@router.post("/", response_model=ExpenseOut, status_code=201)
def create_expense(
    data: ExpenseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Category is already validated by Pydantic; fetch historical amounts
    historical = db.query(Expense.amount).filter(
        Expense.user_id == current_user.id,
        Expense.category == data.category,
    ).all()
    hist_amounts = [h[0] for h in historical]

    is_anomaly, score = detect_anomaly(data.amount, hist_amounts)

    expense = Expense(
        user_id=current_user.id,
        title=data.title,
        amount=data.amount,
        category=data.category,
        date=data.date or datetime.utcnow(),
        notes=data.notes,
        is_anomaly=is_anomaly,
        anomaly_score=score,
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


@router.get("/", response_model=List[ExpenseOut])
def list_expenses(
    category: Optional[str] = None,
    month: Optional[int] = None,
    year: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if category and category not in CATEGORIES:
        raise HTTPException(status_code=400, detail=f"Invalid category: {category}")
    if month and not (1 <= month <= 12):
        raise HTTPException(status_code=400, detail="Month must be between 1 and 12")
    if year and not (2000 <= year <= 2100):
        raise HTTPException(status_code=400, detail="Year must be between 2000 and 2100")

    q = db.query(Expense).filter(Expense.user_id == current_user.id)
    if category:
        q = q.filter(Expense.category == category)
    if month:
        from sqlalchemy import extract
        q = q.filter(extract("month", Expense.date) == month)
    if year:
        from sqlalchemy import extract
        q = q.filter(extract("year", Expense.date) == year)
    return q.order_by(Expense.date.desc()).all()


@router.get("/{expense_id}", response_model=ExpenseOut)
def get_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    e = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.user_id == current_user.id,
    ).first()
    if not e:
        raise HTTPException(status_code=404, detail="Expense not found")
    return e


@router.put("/{expense_id}", response_model=ExpenseOut)
def update_expense(
    expense_id: int,
    data: ExpenseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    e = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.user_id == current_user.id,
    ).first()
    if not e:
        raise HTTPException(status_code=404, detail="Expense not found")
    for field, val in data.model_dump(exclude_none=True).items():
        setattr(e, field, val)
    db.commit()
    db.refresh(e)
    return e


@router.delete("/{expense_id}", status_code=200)
def delete_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    e = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.user_id == current_user.id,
    ).first()
    if not e:
        raise HTTPException(status_code=404, detail="Expense not found")
    db.delete(e)
    db.commit()
    return {"message": "Deleted"}
