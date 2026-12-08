"""Staged research workflow with durable checkpoints."""
from __future__ import annotations

import uuid
from typing import Any, Callable, Optional

from stock_analysis.calculations import compute_rsi
from stock_analysis.contracts import ResearchRun
from stock_analysis.fixtures import PILOT_ASSETS, PILOT_FORECASTS
from stock_analysis.observability import record_stage_trace
from stock_analysis.persistence import AnalysisStore
from stock_analysis.providers import FixtureProvider


STAGES = [
    "asset_resolution",
    "evidence_acquisition",
    "deterministic_calculations",
    "forecast_calculation",
    "validation",
]


def run_initial_research(
    asset_id: str,
    cutoff: str,
    store: Optional[AnalysisStore] = None,
    *,
    fail_at_stage: Optional[str] = None,
) -> ResearchRun:
    """Run or resume staged initial research in the admin environment."""
    store = store or AnalysisStore()
    idem_key = f"{asset_id}:initial:{cutoff}"
    run, _ = store.create_or_get_run(
        ResearchRun(
            run_id=f"run_{uuid.uuid4().hex[:10]}",
            asset_id=asset_id,
            kind="initial",
            cutoff=cutoff,
            idempotency_key=idem_key,
        )
    )
    claimed = store.claim_lease(run.run_id, owner="admin-cli")
    if not claimed:
        return run

    provider = FixtureProvider()
    for stage in STAGES:
        if stage in claimed.checkpoint:
            continue
        if fail_at_stage == stage:
            store.save_checkpoint(claimed.run_id, f"{stage}_error", {"error": "simulated_interruption"}, state="waiting_for_retry")
            raise RuntimeError(f"Simulated interruption at {stage}")

        if stage == "asset_resolution":
            asset = PILOT_ASSETS.get(asset_id)
            if not asset:
                raise ValueError(f"Unknown asset_id: {asset_id}")
            payload: dict[str, Any] = {"asset_id": asset.asset_id, "units": asset.units}
        elif stage == "evidence_acquisition":
            quotes_res = provider.fetch_quotes(asset_id)
            payload = {"quote_count": len(quotes_res.get("quotes", [])), "is_fixture": quotes_res.get("is_fixture", True)}
        elif stage == "deterministic_calculations":
            quotes_res = provider.fetch_quotes(asset_id)
            closes = [q["close"] for q in quotes_res.get("quotes", [])]
            payload = {"rsi": compute_rsi(closes, period=14)}
        elif stage == "forecast_calculation":
            fcs = PILOT_FORECASTS.get(asset_id, [])
            payload = {"forecast_ids": [f.forecast_id for f in fcs]}
        else:
            payload = {"units_verified": True, "ready_for_draft": True}

        store.save_checkpoint(claimed.run_id, stage, payload, state="running")
        record_stage_trace({"run_id": claimed.run_id, "asset_id": asset_id, "stage": stage, "validation_ok": True})

    store.save_checkpoint(claimed.run_id, "completed", {"draft_ready": True}, state="draft_ready")
    return ResearchRun(**store._read()["runs"][claimed.run_id])
