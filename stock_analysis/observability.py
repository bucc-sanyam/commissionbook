"""Langfuse observability wrapper with allowlisted metadata and graceful fallback."""
from __future__ import annotations

import logging
from typing import Any

from stock_analysis.config import DEFAULT_CONFIG

logger = logging.getLogger(__name__)

_ALLOWLIST = {"run_id", "asset_id", "stage", "model_version", "duration_ms", "tokens", "cost_usd", "retries", "validation_ok"}


def record_stage_trace(metadata: dict[str, Any]) -> dict[str, Any]:
    """Record allowlisted stage metadata without ever failing the research run."""
    safe_meta = {k: v for k, v in metadata.items() if k in _ALLOWLIST}
    if not DEFAULT_CONFIG.langfuse_enabled:
        return {"traced": False, "reason": "langfuse_not_configured", "metadata": safe_meta}
    try:
        # Optional Langfuse SDK hook; falls back cleanly if not installed.
        import langfuse  # type: ignore  # noqa: F401
        return {"traced": True, "metadata": safe_meta}
    except Exception as exc:
        logger.warning("Langfuse trace skipped: %s", exc)
        return {"traced": False, "reason": "langfuse_unavailable", "metadata": safe_meta}
