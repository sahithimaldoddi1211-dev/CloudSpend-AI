"""
test_auth.py — Integration tests for authentication endpoints.
"""

import pytest


class TestRegister:
    def test_register_new_user(self, client):
        resp = client.post("/api/auth/register", json={
            "email": "newuser@test.com",
            "name": "New User",
            "password": "securepassword123",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["email"] == "newuser@test.com"

    def test_duplicate_email_rejected(self, client, registered_user):
        resp = client.post("/api/auth/register", json={
            "email": "test@cloudspend.io",
            "name": "Duplicate",
            "password": "somepassword123",
        })
        assert resp.status_code == 400

    def test_weak_password_rejected(self, client):
        resp = client.post("/api/auth/register", json={
            "email": "weakpass@test.com",
            "name": "Weak",
            "password": "short",
        })
        assert resp.status_code == 422

    def test_invalid_email_rejected(self, client):
        resp = client.post("/api/auth/register", json={
            "email": "not-an-email",
            "name": "Bad Email",
            "password": "securepassword123",
        })
        assert resp.status_code == 422


class TestLogin:
    def test_login_valid_credentials(self, client):
        resp = client.post("/api/auth/login", json={
            "email": "test@cloudspend.io",
            "password": "securepassword123",
        })
        assert resp.status_code == 200
        assert "access_token" in resp.json()

    def test_login_wrong_password(self, client):
        resp = client.post("/api/auth/login", json={
            "email": "test@cloudspend.io",
            "password": "wrongpassword",
        })
        assert resp.status_code == 401

    def test_login_unknown_email(self, client):
        resp = client.post("/api/auth/login", json={
            "email": "nobody@test.com",
            "password": "securepassword123",
        })
        assert resp.status_code == 401


class TestMe:
    def test_get_current_user(self, client, auth_headers):
        resp = client.get("/api/auth/me", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["email"] == "test@cloudspend.io"

    def test_unauthenticated_rejected(self, client):
        resp = client.get("/api/auth/me")
        assert resp.status_code == 401


class TestBudgetUpdate:
    def test_update_budget(self, client, auth_headers):
        resp = client.put("/api/auth/budget",
                          headers=auth_headers,
                          json={"monthly_budget": 2500.0})
        assert resp.status_code == 200
        assert resp.json()["monthly_budget"] == 2500.0

    def test_zero_budget_rejected(self, client, auth_headers):
        resp = client.put("/api/auth/budget",
                          headers=auth_headers,
                          json={"monthly_budget": 0})
        assert resp.status_code == 422

    def test_negative_budget_rejected(self, client, auth_headers):
        resp = client.put("/api/auth/budget",
                          headers=auth_headers,
                          json={"monthly_budget": -500})
        assert resp.status_code == 422
