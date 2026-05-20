"""
anomaly.py  —  CloudSpend AI  —  Anomaly detection and budget forecasting.

Detection strategy (three tiers, chosen by history length):
  0 samples   → no flag (insufficient baseline)
  1–4 samples → z-score against the available history (epsilon-protected)
  ≥5 samples  → Isolation Forest with IQR-based contamination estimate

Forecasting strategy (two tiers):
  ≤3 data points → simple linear extrapolation from daily average
  >3 data points → weighted linear regression (recent days weighted 2×)
                   so a spending spike at month-end is reflected more
                   strongly in the projection than one early in the month.
"""

import numpy as np
from typing import List, Tuple
from sklearn.ensemble import IsolationForest


# ── Helpers ───────────────────────────────────────────────────────────────────

def _iqr_contamination(values: List[float]) -> float:
    """
    Estimate a data-driven contamination rate from the IQR.
    Anything above Q3 + 1.5*IQR is a classic outlier; we use the
    fraction of such points (clamped to [0.05, 0.30]) so the model
    is calibrated to the actual spread of this user's history rather
    than a fixed 10 % assumption.
    """
    arr = np.array(values)
    q1, q3 = np.percentile(arr, [25, 75])
    iqr = q3 - q1
    if iqr == 0:
        return 0.05
    fence = q3 + 1.5 * iqr
    outlier_fraction = float(np.mean(arr > fence))
    return float(np.clip(outlier_fraction, 0.05, 0.30))


# ── Public API ────────────────────────────────────────────────────────────────

def detect_anomaly(amount: float, historical_amounts: List[float]) -> Tuple[bool, float]:
    """
    Return (is_anomaly, anomaly_score ∈ [0, 1]).

    Tier 1 — no history: return (False, 0.0).
    Tier 2 — 1–4 samples: z-score fallback with epsilon guard.
    Tier 3 — ≥5 samples: Isolation Forest with IQR-calibrated contamination.
    """
    n = len(historical_amounts)

    # Tier 1 ─ no baseline yet
    if n == 0:
        return False, 0.0

    # Tier 2 ─ z-score fallback
    if n < 5:
        arr = np.array(historical_amounts, dtype=float)
        mean = float(np.mean(arr))
        std  = float(np.std(arr)) if n > 1 else mean * 0.5
        z    = abs(amount - mean) / (std + 1e-9)
        score = float(np.clip(z / 5.0, 0.0, 1.0))
        return z > 2.5, score

    # Tier 3 ─ Isolation Forest
    contamination = _iqr_contamination(historical_amounts)
    X = np.array(historical_amounts + [amount], dtype=float).reshape(-1, 1)
    clf = IsolationForest(contamination=contamination, random_state=42)
    clf.fit(X)
    raw_scores  = clf.decision_function(X)
    predictions = clf.predict(X)

    is_anomaly = bool(predictions[-1] == -1)
    score      = float(np.clip(-raw_scores[-1], 0.0, 1.0))
    return is_anomaly, score


def compute_forecast(amounts: List[float], days_in_month: int, current_day: int) -> float:
    """
    Project month-end spending from the current daily pattern.

    With ≤3 data points: simple linear extrapolation (daily average × remaining days).
    With >3 data points: weighted linear regression where the most recent
    amounts are weighted 2× relative to older ones, so recent acceleration
    in spending is captured more accurately.

    Returns 0.0 if there is no data or current_day is 0.
    """
    if not amounts or current_day <= 0:
        return 0.0

    total = float(sum(amounts))

    if len(amounts) <= 3:
        # Simple path: use daily average
        daily_rate = total / current_day
        projected  = total + daily_rate * (days_in_month - current_day)
        return round(projected, 2)

    # Weighted path: assign day indices and 2× weight to recent half
    n     = len(amounts)
    days  = np.arange(1, n + 1, dtype=float)
    vals  = np.array(amounts, dtype=float)
    mid   = n // 2
    weights = np.ones(n)
    weights[mid:] = 2.0  # recent amounts weighted higher

    # Weighted mean of x and y
    w_sum  = weights.sum()
    x_mean = float((weights * days).sum() / w_sum)
    y_mean = float((weights * vals).sum() / w_sum)

    # Weighted linear regression slope
    numerator   = float((weights * (days - x_mean) * (vals - y_mean)).sum())
    denominator = float((weights * (days - x_mean) ** 2).sum())
    slope = numerator / denominator if denominator != 0 else 0.0

    # Project remaining days using the regression model evaluated at current_day
    daily_at_now = y_mean + slope * (current_day - x_mean)
    daily_at_now = max(daily_at_now, 0.0)  # spending can't be negative

    projected = total + daily_at_now * (days_in_month - current_day)
    return round(projected, 2)
