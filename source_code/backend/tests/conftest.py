"""
conftest.py — shared fixtures for CloudSpend AI tests.

Uses SQLite (in-memory file) so the full suite runs without a
running PostgreSQL instance.
"""

import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Point DATABASE_URL at SQLite BEFORE importing anything from app
os.environ["DATABASE_URL"] = "sqlite:///./test_cloudspend.db"
os.environ["APP_ENV"] = "development"

from app.database import Base, get_db   # noqa: E402  (import after env set)
from app.main import app                # noqa: E402

SQLALCHEMY_TEST_URL = "sqlite:///./test_cloudspend.db"
engine_test = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine_test)
    yield
    Base.metadata.drop_all(bind=engine_test)
    import pathlib
    pathlib.Path("./test_cloudspend.db").unlink(missing_ok=True)


@pytest.fixture(scope="session")
def client(setup_db):
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture(scope="session")
def registered_user(client):
    resp = client.post("/api/auth/register", json={
        "email": "test@cloudspend.io",
        "name": "Test User",
        "password": "securepassword123",
        "monthly_budget": 2000.0,
    })
    assert resp.status_code == 200
    return resp.json()


@pytest.fixture(scope="session")
def auth_headers(registered_user):
    return {"Authorization": f"Bearer {registered_user['access_token']}"}
