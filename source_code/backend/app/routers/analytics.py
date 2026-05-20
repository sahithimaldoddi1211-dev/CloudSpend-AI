from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import extract, func
from datetime import datetime
import calendar
from typing import List

from app.database import get_db
from app.models.models import User, Expense
from app.schemas.schemas import MonthlySummary, CategorySummary
from app.services.auth_service import get_current_user
from app.ai.anomaly import compute_forecast

router = APIRouter()
CATEGORIES = ["housing", "food", "transport", "tuition", "entertainment", "healthcare", "clothing", "other"]


@router.get("/summary", response_model=MonthlySummary)
def get_summary(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    now = datetime.utcnow()
    expenses = db.query(Expense).filter(
        Expense.user_id == current_user.id,
        extract("month", Expense.date) == now.month,
        extract("year", Expense.date) == now.year
    ).all()

    total = sum(e.amount for e in expenses)
    budget = current_user.monthly_budget
    anomaly_count = sum(1 for e in expenses if e.is_anomaly)

    cat_map = {}
    for e in expenses:
        cat_map.setdefault(e.category, {"total": 0.0, "count": 0})
        cat_map[e.category]["total"] += e.amount
        cat_map[e.category]["count"] += 1

    categories = [
        CategorySummary(
            category=cat,
            total=round(v["total"], 2),
            count=v["count"],
            percent=round(v["total"] / total * 100, 1) if total > 0 else 0.0
        )
        for cat, v in cat_map.items()
    ]

    return MonthlySummary(
        total_spent=round(total, 2),
        monthly_budget=budget,
        remaining=round(budget - total, 2),
        percent_used=round(total / budget * 100, 1) if budget > 0 else 0.0,
        categories=categories,
        anomaly_count=anomaly_count
    )


@router.get("/forecast")
def get_forecast(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    now = datetime.utcnow()
    days_in_month = calendar.monthrange(now.year, now.month)[1]

    expenses = db.query(Expense).filter(
        Expense.user_id == current_user.id,
        extract("month", Expense.date) == now.month,
        extract("year", Expense.date) == now.year
    ).all()

    total = sum(e.amount for e in expenses)
    total_forecast = compute_forecast([e.amount for e in expenses], days_in_month, now.day)

    cat_data = {}
    for e in expenses:
        cat_data.setdefault(e.category, []).append(e.amount)

    forecasts = []
    budget_per_cat = current_user.monthly_budget / len(CATEGORIES)
    for cat in CATEGORIES:
        amounts = cat_data.get(cat, [])
        current = sum(amounts)
        predicted = compute_forecast(amounts, days_in_month, now.day)
        forecasts.append({
            "category": cat,
            "current_spent": round(current, 2),
            "predicted_month_end": round(predicted, 2),
            "budget_limit": round(budget_per_cat, 2),
            "over_budget": predicted > budget_per_cat
        })

    return {
        "forecasts": forecasts,
        "total_current": round(total, 2),
        "total_forecast": round(total_forecast, 2),
        "monthly_budget": current_user.monthly_budget,
        "over_budget": total_forecast > current_user.monthly_budget
    }


@router.get("/trends")
def get_trends(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    rows = db.query(
        extract("year", Expense.date).label("year"),
        extract("month", Expense.date).label("month"),
        func.sum(Expense.amount).label("total")
    ).filter(Expense.user_id == current_user.id).group_by("year", "month").order_by("year", "month").all()

    return [{"year": int(r.year), "month": int(r.month), "total": round(r.total, 2)} for r in rows]


@router.get("/anomalies")
def get_anomalies(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    anomalies = db.query(Expense).filter(
        Expense.user_id == current_user.id,
        Expense.is_anomaly == True
    ).order_by(Expense.date.desc()).limit(20).all()
    return anomalies
