"""Configuration for stock_analysis workflows, budgets, and publication defaults."""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AnalysisConfig:
    vercel_budget_seconds: int = int(os.environ.get("ANALYSIS_VERCEL_BUDGET_SECONDS", "40"))
    provider_timeout_seconds: int = int(os.environ.get("ANALYSIS_PROVIDER_TIMEOUT_SECONDS", "12"))
    max_retries: int = int(os.environ.get("ANALYSIS_MAX_RETRIES", "3"))
    review_intervals_days: tuple[int, ...] = (1, 3, 7)
    default_auto_publish_updates: bool = True
    require_review_for_first_report: bool = True
    langfuse_enabled: bool = bool(os.environ.get("LANGFUSE_PUBLIC_KEY") and os.environ.get("LANGFUSE_SECRET_KEY"))
    model_version: str = os.environ.get("ANALYSIS_MODEL_VERSION", "baseline-quantile-v1")
    config_version: str = "v1"


DEFAULT_CONFIG = AnalysisConfig()
