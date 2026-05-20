from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import User
from app.schemas.schemas import NLQueryRequest, NLQueryResponse
from app.services.auth_service import get_current_user
from app.ai.nlp import query_expenses_nl
from app.routers.analytics import get_summary

router = APIRouter()


@router.post("/query", response_model=NLQueryResponse)
def nl_query(request: NLQueryRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    summary = get_summary(db=db, current_user=current_user)
    answer = query_expenses_nl(request.question, summary.model_dump())
    return NLQueryResponse(question=request.question, answer=answer, data={"summary": summary})


@router.get("/status")
def ai_status():
    import os
    has_key = bool(os.getenv("ANTHROPIC_API_KEY", ""))
    return {
        "anomaly_detection": "active (Isolation Forest)",
        "forecasting": "active (linear extrapolation)",
        "nlp_interface": "active (Claude API)" if has_key else "active (rule-based fallback)",
        "llm_model": "claude-haiku-4-5" if has_key else "rule-based"
    }
