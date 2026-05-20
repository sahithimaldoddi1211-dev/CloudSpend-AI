"""
test_schemas.py — Unit tests for Pydantic validation rules.

These tests verify that the business-rule validators on the schemas
reject invalid inputs and accept valid ones, independently of any HTTP layer.
"""

import pytest
from datetime import datetime, timedelta
from pydantic import ValidationError

from app.schemas.schemas import (
    UserCreate, BudgetUpdate, ExpenseCreate, ExpenseUpdate, NLQueryRequest
)


# ── UserCreate ────────────────────────────────────────────────────────────────

class TestUserCreate:
    def test_valid_user(self):
        u = UserCreate(email="a@b.com", name="Alice", password="strongpass1")
        assert u.name == "Alice"

    def test_empty_name_rejected(self):
        with pytest.raises(ValidationError) as exc:
            UserCreate(email="a@b.com", name="   ", password="strongpass1")
        assert "Name cannot be empty" in str(exc.value)

    def test_name_too_long_rejected(self):
        with pytest.raises(ValidationError):
            UserCreate(email="a@b.com", name="x" * 101, password="strongpass1")

    def test_short_password_rejected(self):
        with pytest.raises(ValidationError) as exc:
            UserCreate(email="a@b.com", name="Bob", password="short")
        assert "at least 8 characters" in str(exc.value)

    def test_zero_budget_rejected(self):
        with pytest.raises(ValidationError):
            UserCreate(email="a@b.com", name="Bob", password="strongpass1", monthly_budget=0)

    def test_negative_budget_rejected(self):
        with pytest.raises(ValidationError):
            UserCreate(email="a@b.com", name="Bob", password="strongpass1", monthly_budget=-100)

    def test_excessive_budget_rejected(self):
        with pytest.raises(ValidationError):
            UserCreate(email="a@b.com", name="Bob", password="strongpass1", monthly_budget=2_000_000)

    def test_invalid_email_rejected(self):
        with pytest.raises(ValidationError):
            UserCreate(email="not-an-email", name="Bob", password="strongpass1")


# ── ExpenseCreate ─────────────────────────────────────────────────────────────

class TestExpenseCreate:
    def _valid(self, **overrides):
        defaults = {"title": "Lunch", "amount": 12.50, "category": "food"}
        return {**defaults, **overrides}

    def test_valid_expense(self):
        e = ExpenseCreate(**self._valid())
        assert e.amount == 12.50
        assert e.category == "food"

    def test_amount_rounded_to_two_decimals(self):
        e = ExpenseCreate(**self._valid(amount=9.999))
        assert e.amount == 10.0

    def test_zero_amount_rejected(self):
        with pytest.raises(ValidationError):
            ExpenseCreate(**self._valid(amount=0))

    def test_negative_amount_rejected(self):
        with pytest.raises(ValidationError):
            ExpenseCreate(**self._valid(amount=-5.0))

    def test_amount_over_limit_rejected(self):
        with pytest.raises(ValidationError):
            ExpenseCreate(**self._valid(amount=200_000))

    def test_empty_title_rejected(self):
        with pytest.raises(ValidationError):
            ExpenseCreate(**self._valid(title="  "))

    def test_title_too_long_rejected(self):
        with pytest.raises(ValidationError):
            ExpenseCreate(**self._valid(title="x" * 201))

    def test_invalid_category_rejected(self):
        with pytest.raises(ValidationError) as exc:
            ExpenseCreate(**self._valid(category="luxury"))
        assert "Category must be one of" in str(exc.value)

    def test_category_normalised_to_lowercase(self):
        e = ExpenseCreate(**self._valid(category="FOOD"))
        assert e.category == "food"

    def test_future_date_rejected(self):
        future = datetime.utcnow() + timedelta(days=1)
        with pytest.raises(ValidationError) as exc:
            ExpenseCreate(**self._valid(date=future))
        assert "future" in str(exc.value)

    def test_notes_too_long_rejected(self):
        with pytest.raises(ValidationError):
            ExpenseCreate(**self._valid(notes="x" * 1001))

    def test_all_valid_categories_accepted(self):
        cats = ["housing", "food", "transport", "tuition", "entertainment",
                "healthcare", "clothing", "other"]
        for cat in cats:
            e = ExpenseCreate(**self._valid(category=cat))
            assert e.category == cat


# ── BudgetUpdate ──────────────────────────────────────────────────────────────

class TestBudgetUpdate:
    def test_valid_budget(self):
        b = BudgetUpdate(monthly_budget=1500.0)
        assert b.monthly_budget == 1500.0

    def test_budget_rounded(self):
        b = BudgetUpdate(monthly_budget=1234.567)
        assert b.monthly_budget == 1234.57

    def test_zero_budget_rejected(self):
        with pytest.raises(ValidationError):
            BudgetUpdate(monthly_budget=0)

    def test_negative_budget_rejected(self):
        with pytest.raises(ValidationError):
            BudgetUpdate(monthly_budget=-1)


# ── NLQueryRequest ────────────────────────────────────────────────────────────

class TestNLQueryRequest:
    def test_valid_question(self):
        q = NLQueryRequest(question="What is my top category?")
        assert "top category" in q.question

    def test_empty_question_rejected(self):
        with pytest.raises(ValidationError):
            NLQueryRequest(question="   ")

    def test_question_too_long_rejected(self):
        with pytest.raises(ValidationError):
            NLQueryRequest(question="x" * 501)
