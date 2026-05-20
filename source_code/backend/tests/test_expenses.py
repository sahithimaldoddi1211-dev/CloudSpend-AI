"""
test_expenses.py — Integration tests for expense CRUD endpoints.
"""

import pytest


VALID_EXPENSE = {
    "title": "Grocery run",
    "amount": 45.50,
    "category": "food",
}


class TestCreateExpense:
    def test_create_valid_expense(self, client, auth_headers):
        resp = client.post("/api/expenses/", headers=auth_headers, json=VALID_EXPENSE)
        assert resp.status_code == 201
        data = resp.json()
        assert data["title"] == "Grocery run"
        assert data["amount"] == 45.50
        assert data["category"] == "food"
        assert "is_anomaly" in data
        assert "anomaly_score" in data

    def test_anomaly_fields_present(self, client, auth_headers):
        resp = client.post("/api/expenses/", headers=auth_headers, json=VALID_EXPENSE)
        data = resp.json()
        assert isinstance(data["is_anomaly"], bool)
        assert 0.0 <= data["anomaly_score"] <= 1.0

    def test_zero_amount_rejected(self, client, auth_headers):
        bad = {**VALID_EXPENSE, "amount": 0}
        resp = client.post("/api/expenses/", headers=auth_headers, json=bad)
        assert resp.status_code == 422

    def test_negative_amount_rejected(self, client, auth_headers):
        bad = {**VALID_EXPENSE, "amount": -10}
        resp = client.post("/api/expenses/", headers=auth_headers, json=bad)
        assert resp.status_code == 422

    def test_invalid_category_rejected(self, client, auth_headers):
        bad = {**VALID_EXPENSE, "category": "luxury_yacht"}
        resp = client.post("/api/expenses/", headers=auth_headers, json=bad)
        assert resp.status_code == 422

    def test_empty_title_rejected(self, client, auth_headers):
        bad = {**VALID_EXPENSE, "title": "   "}
        resp = client.post("/api/expenses/", headers=auth_headers, json=bad)
        assert resp.status_code == 422

    def test_unauthenticated_rejected(self, client):
        resp = client.post("/api/expenses/", json=VALID_EXPENSE)
        assert resp.status_code == 401

    def test_all_categories_accepted(self, client, auth_headers):
        cats = ["housing", "food", "transport", "tuition", "entertainment",
                "healthcare", "clothing", "other"]
        for cat in cats:
            resp = client.post("/api/expenses/", headers=auth_headers,
                               json={**VALID_EXPENSE, "category": cat})
            assert resp.status_code == 201, f"Category {cat} was rejected unexpectedly"


class TestListExpenses:
    def test_list_returns_array(self, client, auth_headers):
        resp = client.get("/api/expenses/", headers=auth_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_filter_by_category(self, client, auth_headers):
        resp = client.get("/api/expenses/?category=food", headers=auth_headers)
        assert resp.status_code == 200
        for item in resp.json():
            assert item["category"] == "food"

    def test_invalid_category_filter_rejected(self, client, auth_headers):
        resp = client.get("/api/expenses/?category=notreal", headers=auth_headers)
        assert resp.status_code == 400

    def test_unauthenticated_rejected(self, client):
        resp = client.get("/api/expenses/")
        assert resp.status_code == 401


class TestGetExpense:
    def test_get_existing_expense(self, client, auth_headers):
        create = client.post("/api/expenses/", headers=auth_headers,
                             json={**VALID_EXPENSE, "title": "Specific item"})
        eid = create.json()["id"]
        resp = client.get(f"/api/expenses/{eid}", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["id"] == eid

    def test_get_nonexistent_expense(self, client, auth_headers):
        resp = client.get("/api/expenses/999999", headers=auth_headers)
        assert resp.status_code == 404


class TestDeleteExpense:
    def test_delete_expense(self, client, auth_headers):
        create = client.post("/api/expenses/", headers=auth_headers, json=VALID_EXPENSE)
        eid = create.json()["id"]
        resp = client.delete(f"/api/expenses/{eid}", headers=auth_headers)
        assert resp.status_code == 200
        # Confirm it is gone
        assert client.get(f"/api/expenses/{eid}", headers=auth_headers).status_code == 404

    def test_delete_nonexistent_expense(self, client, auth_headers):
        resp = client.delete("/api/expenses/999999", headers=auth_headers)
        assert resp.status_code == 404
