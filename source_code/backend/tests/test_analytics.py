"""
test_analytics.py — Integration tests for analytics and AI endpoints.
"""

import pytest


def _add_expense(client, headers, category, amount, title="Test"):
    return client.post("/api/expenses/", headers=headers,
                       json={"title": title, "amount": amount, "category": category})


class TestSummaryEndpoint:
    def test_summary_returns_expected_keys(self, client, auth_headers):
        resp = client.get("/api/analytics/summary", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        for key in ["total_spent", "monthly_budget", "remaining", "percent_used",
                    "categories", "anomaly_count"]:
            assert key in data, f"Missing key: {key}"

    def test_summary_totals_consistent(self, client, auth_headers):
        _add_expense(client, auth_headers, "food", 100.0, "food item")
        resp = client.get("/api/analytics/summary", headers=auth_headers)
        data = resp.json()
        assert data["total_spent"] >= 100.0
        assert abs(data["remaining"] - (data["monthly_budget"] - data["total_spent"])) < 0.01

    def test_unauthenticated_rejected(self, client):
        assert client.get("/api/analytics/summary").status_code == 401


class TestForecastEndpoint:
    def test_forecast_returns_expected_keys(self, client, auth_headers):
        _add_expense(client, auth_headers, "transport", 30.0)
        resp = client.get("/api/analytics/forecast", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        for key in ["forecasts", "total_current", "total_forecast", "monthly_budget", "over_budget"]:
            assert key in data

    def test_forecast_has_all_categories(self, client, auth_headers):
        resp = client.get("/api/analytics/forecast", headers=auth_headers)
        cats = {f["category"] for f in resp.json()["forecasts"]}
        expected = {"housing", "food", "transport", "tuition", "entertainment",
                    "healthcare", "clothing", "other"}
        assert expected == cats

    def test_over_budget_flag_type(self, client, auth_headers):
        resp = client.get("/api/analytics/forecast", headers=auth_headers)
        assert isinstance(resp.json()["over_budget"], bool)


class TestTrendsEndpoint:
    def test_trends_returns_list(self, client, auth_headers):
        resp = client.get("/api/analytics/trends", headers=auth_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_trends_entries_have_correct_shape(self, client, auth_headers):
        _add_expense(client, auth_headers, "food", 50.0)
        resp = client.get("/api/analytics/trends", headers=auth_headers)
        for entry in resp.json():
            assert "year" in entry
            assert "month" in entry
            assert "total" in entry


class TestAIStatusEndpoint:
    def test_status_returns_expected_keys(self, client):
        resp = client.get("/api/ai/status")
        assert resp.status_code == 200
        data = resp.json()
        assert "anomaly_detection" in data
        assert "forecasting" in data
        assert "nlp_interface" in data


class TestAIQueryEndpoint:
    def test_query_returns_answer(self, client, auth_headers):
        resp = client.post("/api/ai/query",
                           headers=auth_headers,
                           json={"question": "How much have I spent?"})
        assert resp.status_code == 200
        data = resp.json()
        assert "answer" in data
        assert len(data["answer"]) > 0

    def test_empty_question_rejected(self, client, auth_headers):
        resp = client.post("/api/ai/query",
                           headers=auth_headers,
                           json={"question": "   "})
        assert resp.status_code == 422

    def test_unauthenticated_rejected(self, client):
        resp = client.post("/api/ai/query", json={"question": "Hello?"})
        assert resp.status_code == 401
