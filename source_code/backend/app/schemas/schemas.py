from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List, Any
from datetime import datetime

CATEGORIES = ["housing", "food", "transport", "tuition", "entertainment", "healthcare", "clothing", "other"]

# ── Auth ──────────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    email: EmailStr
    name: str
    password: str
    monthly_budget: Optional[float] = 1500.0

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Name cannot be empty")
        if len(v) > 100:
            raise ValueError("Name must be 100 characters or fewer")
        return v

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v

    @field_validator("monthly_budget")
    @classmethod
    def budget_positive(cls, v):
        if v is not None and v <= 0:
            raise ValueError("Monthly budget must be greater than 0")
        if v is not None and v > 1_000_000:
            raise ValueError("Monthly budget cannot exceed $1,000,000")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: str
    name: str
    monthly_budget: float
    created_at: datetime
    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserOut


# ── Expenses ──────────────────────────────────────────────────────────────────

class ExpenseCreate(BaseModel):
    title: str
    amount: float
    category: str
    date: Optional[datetime] = None
    notes: Optional[str] = None

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Title cannot be empty")
        if len(v) > 200:
            raise ValueError("Title must be 200 characters or fewer")
        return v

    @field_validator("amount")
    @classmethod
    def amount_valid(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Amount must be greater than 0")
        if v > 100_000:
            raise ValueError("Single expense cannot exceed $100,000")
        return round(v, 2)

    @field_validator("category")
    @classmethod
    def category_valid(cls, v: str) -> str:
        v = v.lower().strip()
        if v not in CATEGORIES:
            raise ValueError(f"Category must be one of: {', '.join(CATEGORIES)}")
        return v

    @field_validator("notes")
    @classmethod
    def notes_length(cls, v):
        if v is not None and len(v) > 1000:
            raise ValueError("Notes must be 1000 characters or fewer")
        return v

    @field_validator("date")
    @classmethod
    def date_not_future(cls, v):
        if v is not None and v > datetime.utcnow():
            raise ValueError("Expense date cannot be in the future")
        return v


class ExpenseOut(BaseModel):
    id: int
    title: str
    amount: float
    category: str
    date: datetime
    notes: Optional[str]
    is_anomaly: bool
    anomaly_score: float
    model_config = {"from_attributes": True}


class ExpenseUpdate(BaseModel):
    title: Optional[str] = None
    amount: Optional[float] = None
    category: Optional[str] = None
    date: Optional[datetime] = None
    notes: Optional[str] = None

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v):
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError("Title cannot be empty")
            if len(v) > 200:
                raise ValueError("Title must be 200 characters or fewer")
        return v

    @field_validator("amount")
    @classmethod
    def amount_valid(cls, v):
        if v is not None:
            if v <= 0:
                raise ValueError("Amount must be greater than 0")
            if v > 100_000:
                raise ValueError("Single expense cannot exceed $100,000")
            return round(v, 2)
        return v

    @field_validator("category")
    @classmethod
    def category_valid(cls, v):
        if v is not None:
            v = v.lower().strip()
            if v not in CATEGORIES:
                raise ValueError(f"Category must be one of: {', '.join(CATEGORIES)}")
        return v


# ── Analytics ─────────────────────────────────────────────────────────────────

class CategorySummary(BaseModel):
    category: str
    total: float
    count: int
    percent: float


class MonthlySummary(BaseModel):
    total_spent: float
    monthly_budget: float
    remaining: float
    percent_used: float
    categories: List[CategorySummary]
    anomaly_count: int


# ── AI ────────────────────────────────────────────────────────────────────────

class NLQueryRequest(BaseModel):
    question: str

    @field_validator("question")
    @classmethod
    def question_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Question cannot be empty")
        if len(v) > 500:
            raise ValueError("Question must be 500 characters or fewer")
        return v


class NLQueryResponse(BaseModel):
    question: str
    answer: str
    data: Optional[Any] = None


class BudgetUpdate(BaseModel):
    monthly_budget: float

    @field_validator("monthly_budget")
    @classmethod
    def budget_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Monthly budget must be greater than 0")
        if v > 1_000_000:
            raise ValueError("Monthly budget cannot exceed $1,000,000")
        return round(v, 2)
