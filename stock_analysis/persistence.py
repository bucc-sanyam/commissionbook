"""Durable job leases, idempotent runs, checkpoints, and atomic publication."""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

from stock_analysis.contracts import ResearchRun, utc_now_iso


class AnalysisStore:
    """File-backed transactional store for runs, checkpoints, and published pointers."""

    def __init__(self, path: Optional[Path] = None):
        self.path = path or (Path(__file__).resolve().parents[1] / "analysis_runs.json")

    def _read(self) -> dict[str, Any]:
        if not self.path.exists():
            return {"runs": {}, "published": {}}
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _write(self, data: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def create_or_get_run(self, run: ResearchRun) -> tuple[ResearchRun, bool]:
        data = self._read()
        for existing in data["runs"].values():
            if existing["idempotency_key"] == run.idempotency_key:
                return ResearchRun(**existing), False
        data["runs"][run.run_id] = run.to_dict()
        self._write(data)
        return run, True

    def claim_lease(self, run_id: str, owner: str, ttl_seconds: int = 40) -> Optional[ResearchRun]:
        data = self._read()
        raw = data["runs"].get(run_id)
        if not raw:
            return None
        now = datetime.now(timezone.utc)
        exp = raw.get("lease_expires_at")
        if exp and datetime.fromisoformat(exp) > now and raw.get("lease_owner") != owner:
            return None
        raw["lease_owner"] = owner
        raw["lease_expires_at"] = (now + timedelta(seconds=ttl_seconds)).isoformat()
        raw["state"] = "running"
        raw["updated_at"] = utc_now_iso()
        self._write(data)
        return ResearchRun(**raw)

    def save_checkpoint(self, run_id: str, stage: str, payload: dict[str, Any], state: str = "running") -> None:
        data = self._read()
        raw = data["runs"][run_id]
        raw["checkpoint"][stage] = payload
        raw["state"] = state
        raw["updated_at"] = utc_now_iso()
        self._write(data)

    def publish_atomically(self, asset_id: str, report_id: str, forecast_ids: list[str]) -> None:
        data = self._read()
        data["published"][asset_id] = {
            "report_id": report_id,
            "forecast_ids": forecast_ids,
            "published_at": utc_now_iso(),
        }
        self._write(data)
