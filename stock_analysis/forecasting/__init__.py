"""Horizon models, target date resolution, and point-in-time evaluation."""
from stock_analysis.forecasting.evaluator import (
    evaluate_forecast_outcome,
    historical_return_baseline,
    resolve_target_date,
)

__all__ = [
    "evaluate_forecast_outcome",
    "historical_return_baseline",
    "resolve_target_date",
]
