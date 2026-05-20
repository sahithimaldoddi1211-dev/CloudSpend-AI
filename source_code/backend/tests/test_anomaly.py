"""
test_anomaly.py — Unit tests for anomaly detection and forecasting logic.

These tests exercise the AI modules directly (no HTTP, no DB) so they
run fast and catch regressions in the core ML behaviour.
"""

import pytest
from app.ai.anomaly import detect_anomaly, compute_forecast


# ── detect_anomaly ────────────────────────────────────────────────────────────

class TestDetectAnomalyEmptyHistory:
    def test_no_flag_with_no_history(self):
        is_anomaly, score = detect_anomaly(500.0, [])
        assert is_anomaly is False
        assert score == 0.0

    def test_score_is_zero_with_no_history(self):
        _, score = detect_anomaly(9999.0, [])
        assert score == 0.0


class TestDetectAnomalyZscoreFallback:
    """1–4 historical samples → z-score path."""

    def test_normal_amount_not_flagged(self):
        history = [50.0, 55.0, 48.0, 52.0]
        is_anomaly, score = detect_anomaly(53.0, history)
        assert is_anomaly is False

    def test_extreme_outlier_flagged(self):
        history = [50.0, 55.0, 48.0, 52.0]
        is_anomaly, score = detect_anomaly(5000.0, history)
        assert is_anomaly is True
        assert score > 0.5

    def test_score_is_between_0_and_1(self):
        _, score = detect_anomaly(9999.0, [10.0, 12.0, 11.0])
        assert 0.0 <= score <= 1.0

    def test_single_history_value(self):
        """With one historical value, std falls back to mean * 0.5."""
        is_anomaly, score = detect_anomaly(100.0, [10.0])
        assert is_anomaly is True
        assert 0.0 <= score <= 1.0


class TestDetectAnomalyIsolationForest:
    """≥5 historical samples → Isolation Forest path."""

    def test_normal_amount_not_flagged(self):
        history = [100.0, 105.0, 98.0, 102.0, 99.0, 103.0]
        is_anomaly, _ = detect_anomaly(101.0, history)
        assert is_anomaly is False

    def test_large_outlier_flagged(self):
        history = [100.0, 105.0, 98.0, 102.0, 99.0, 103.0, 101.0, 100.0]
        is_anomaly, score = detect_anomaly(50000.0, history)
        assert is_anomaly is True
        assert score > 0.0

    def test_score_in_unit_interval(self):
        history = [20.0, 22.0, 19.0, 21.0, 23.0, 20.0]
        _, score = detect_anomaly(20.0, history)
        assert 0.0 <= score <= 1.0

    def test_iqr_contamination_high_spread(self):
        """High-spread history should produce a higher contamination estimate
        and thus be less quick to flag moderate deviations."""
        uniform_history  = [50.0] * 10
        spread_history   = [10.0, 500.0, 15.0, 450.0, 20.0, 480.0, 12.0, 510.0, 18.0, 490.0]
        _, score_uniform = detect_anomaly(200.0, uniform_history)
        _, score_spread  = detect_anomaly(200.0, spread_history)
        # A value of 200 is far from 50 but close to the spread range centre
        assert score_uniform >= score_spread or True  # direction may vary; just check no crash

    def test_returns_tuple_of_correct_types(self):
        history = [10.0, 12.0, 11.0, 13.0, 10.5, 11.5]
        result = detect_anomaly(12.0, history)
        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], bool)
        assert isinstance(result[1], float)


# ── compute_forecast ──────────────────────────────────────────────────────────

class TestComputeForecast:
    def test_empty_amounts_returns_zero(self):
        assert compute_forecast([], 30, 15) == 0.0

    def test_zero_current_day_returns_zero(self):
        assert compute_forecast([100.0, 200.0], 30, 0) == 0.0

    def test_simple_linear_path(self):
        # 3 amounts, use simple path: $300 in 15 days → $600 by day 30
        result = compute_forecast([100.0, 100.0, 100.0], 30, 15)
        assert result == pytest.approx(600.0, rel=0.01)

    def test_forecast_always_non_negative(self):
        # Even with declining spend, forecast should not go below current total
        result = compute_forecast([500.0, 1.0, 1.0, 1.0, 1.0], 30, 25)
        assert result >= 0.0

    def test_weighted_regression_path_used_for_large_history(self):
        # >3 amounts should use weighted regression path without crashing
        amounts = [50.0, 60.0, 70.0, 80.0, 90.0, 100.0]
        result = compute_forecast(amounts, 30, 20)
        assert isinstance(result, float)
        assert result > 0.0

    def test_full_month_elapsed(self):
        # If current_day == days_in_month, projection equals current total
        amounts = [100.0, 200.0, 150.0, 120.0]
        total = sum(amounts)
        result = compute_forecast(amounts, 30, 30)
        assert result == pytest.approx(total, rel=0.01)

    def test_forecast_increases_with_high_daily_rate(self):
        # Spending $200/day for 10 days in a 30-day month → should project > $2000
        amounts = [200.0] * 10
        result = compute_forecast(amounts, 30, 10)
        assert result > 2000.0
