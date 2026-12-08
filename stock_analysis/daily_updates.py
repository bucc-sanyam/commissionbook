"""Time-bounded incremental update entry point for Vercel."""
from __future__ import annotations

import time
import uuid
from typing import Any, Optional

from stock_analysis.config import DEFAULT_CONFIG
from stock_analysis.contracts import ResearchRun, utc_now_iso
from stock_analysis.fixtures import PILOT_ASSETS
from stock_analysis.persistence import AnalysisStore
from stock_analysis.providers import FixtureProvider


def run_bounded_daily_updates(
    asset_ids: Optional[list[str]] = None,
    budget_seconds: Optional[int] = None,
    store: Optional[AnalysisStore] = None,
) -> dict[str, Any]:
    """Claim due work for enabled assets within wall-clock budget and return counts."""
    start = time.monotonic()
    budget = budget_seconds if budget_seconds is not None else DEFAULT_CONFIG.vercel_budget_seconds
    store = store or AnalysisStore()
    targets = asset_ids or [aid for aid, a in PILOT_ASSETS.items() if a.research_enabled]
    cutoff = utc_now_iso()[:10]
    provider = FixtureProvider()

    completed = 0
    pending = 0
    failed = 0

    for aid in targets:
        elapsed = time.monotonic() - start
        if elapsed >= max(1, budget - 2):
            pending += 1
            continue
        idem_key = f"{aid}:update:{cutoff}:{DEFAULT_CONFIG.config_version}"
        run, created = store.create_or_get_run(
            ResearchRun(
                run_id=f"upd_{uuid.uuid4().hex[:10]}",
                asset_id=aid,
                kind="update",
                cutoff=cutoff,
                idempotency_key=idem_key,
            )
        )
        if not created and run.state == "complete":
            completed += 1
            continue
        claimed = store.claim_lease(run.run_id, owner="vercel-cron", ttl_seconds=budget)
        if not claimed:
            pending += 1
            continue
        try:
            res = provider.fetch_quotes(aid, limit=5)
            store.save_checkpoint(claimed.run_id, "incremental_quotes", {"count": len(res.get("quotes", []))}, state="complete")
            completed += 1
        except Exception as exc:
            store.save_checkpoint(claimed.run_id, "error", {"error": str(exc)}, state="failed")
            failed += 1

    return {
        "completed": completed,
        "pending": pending,
        "failed": failed,
        "elapsed_seconds": round(time.monotonic() - start, 3),
        "budget_seconds": budget,
    }
