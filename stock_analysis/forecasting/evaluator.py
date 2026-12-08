"""Horizon target-date resolution, baseline quantile model, and outcome evaluation."""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from stock_analysis.contracts import Forecast, Horizon


def resolve_target_date(issue_date: str, horizon: Horizon) -> str:
    """Resolve 1w as 5 trading sessions (~7 calendar days) and others as calendar offsets."""
    base = date.fromisoformat(issue_date[:10])
    if horizon == "1w":
        # 5 trading sessions (skipping Sat/Sun)
        added = 0
        cur = base
        while added < 5:
            cur += timedelta(days=1)
            if cur.weekday() < 5:
                added += 1
        return cur.isoformat()
    days_map = {"1m": 30, "3m": 90, "6m": 180, "1y": 365}
    return (base + timedelta(days=days_map[horizon])).isoformat()


def historical_return_baseline(
    closes: list[float],
    horizon: Horizon,
    min_history: int = 10,
) -> dict[str, Any]:
    """Transparent historical-return baseline; exposes insufficient history."""
    if len(closes) < min_history:
        return {"status": "unavailable", "reason": f"Requires at least {min_history} observations (got {len(closes)})"}
    returns = [(closes[i] - closes[i - 1]) / closes[i - 1] for i in range(1, len(closes)) if closes[i - 1] > 0]
    if not returns:
        return {"status": "unavailable", "reason": "No valid positive price returns"}
    mean_ret = sum(returns) / len(returns)
    sorted_r = sorted(returns)
    q_low = sorted_r[max(0, int(0.15 * len(sorted_r)))]
    q_high = sorted_r[min(len(sorted_r) - 1, int(0.85 * len(sorted_r)))]
    scale = {"1w": 5, "1m": 21, "3m": 63, "6m": 126, "1y": 252}[horizon]
    anchor = closes[-1]
    return {
        "status": "ok",
        "anchor_price": anchor,
        "downside": round(anchor * (1.0 + q_low * (scale ** 0.5)), 2),
        "central": round(anchor * (1.0 + mean_ret * scale), 2),
        "upside": round(anchor * (1.0 + q_high * (scale ** 0.5)), 2),
        "sample_count": len(returns),
    }


def evaluate_forecast_outcome(forecast: Forecast, actual_price: float) -> dict[str, Any]:
    """Evaluate a preserved forecast against actual observed outcome."""
    if forecast.unavailable_reason or forecast.central is None or forecast.downside is None or forecast.upside is None:
        return {"forecast_id": forecast.forecast_id, "status": "not_evaluable"}
    err_abs = round(actual_price - forecast.central, 2)
    err_pct = round((err_abs / forecast.central) * 100.0, 2) if forecast.central else None
    in_range = forecast.downside <= actual_price <= forecast.upside
    return {
        "forecast_id": forecast.forecast_id,
        "status": "evaluated",
        "actual_price": actual_price,
        "error_abs": err_abs,
        "error_pct": err_pct,
        "in_range": in_range,
    }
