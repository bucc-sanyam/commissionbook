"""Repository adapter for analysis, client requests, admin drafts, and learning progress."""
from __future__ import annotations

import json
import uuid
from typing import Any, Optional

from portal.backend.database import get_db
from stock_analysis.contracts import LearningProgress, ResearchRequest, utc_now_iso
from stock_analysis.fixtures import (
    PILOT_ASSETS,
    PILOT_EVIDENCE,
    PILOT_FORECASTS,
    PILOT_QUOTES,
    PILOT_REPORTS,
    PILOT_SERIES,
)


def _load_state(*, for_update: bool = False) -> dict[str, Any]:
    db = get_db()
    if for_update:
        # The insert acquires SQLite's write lock before the read. PostgreSQL
        # locks the existing row explicitly until the request transaction ends.
        db.execute(
            "INSERT INTO analysis_portal_state (id, payload) VALUES (1, '{}') "
            "ON CONFLICT (id) DO NOTHING"
        )
    query = "SELECT payload FROM analysis_portal_state WHERE id = 1"
    if for_update and db.postgres:
        query += " FOR UPDATE"
    row = db.execute(query).fetchone()
    return json.loads(row["payload"]) if row else {}


def _save_state(state: dict[str, Any]) -> None:
    get_db().execute(
        "UPDATE analysis_portal_state SET payload = ? WHERE id = 1",
        (json.dumps(state),),
    )


_TICKER_CANDIDATES: dict[str, tuple[str, ...]] = {
    "eq_bls_polymers": ("BLS POLYMERS", "BLSPOLY", "BLSPOLY.NS"),
    "eq_technocraft_ventures": ("TECHNOCRAFT VENTURES", "TECHNOCRAF", "TECHNOCRAF.NS"),
    "cmd_mcx_gold": ("MCX GOLD", "GOLD"),
}


def _get_live_ticker_quote(asset_id: str, units: str) -> Optional[dict[str, Any]]:
    """Read latest price from the portal's stock_prices table if available."""
    candidates = _TICKER_CANDIDATES.get(asset_id, ())
    if not candidates:
        return None
    try:
        from flask import has_app_context
        if not has_app_context():
            return None
        from portal.backend.database import get_db
        db = get_db()
        placeholders = ",".join("?" for _ in candidates)
        row = db.execute(
            f"SELECT stock, current_price, updated_at FROM stock_prices WHERE UPPER(TRIM(stock)) IN ({placeholders}) ORDER BY updated_at DESC LIMIT 1",
            tuple(c.upper() for c in candidates),
        ).fetchone()
        if row and row["current_price"] is not None and float(row["current_price"]) > 0:
            return {
                "series_id": f"ticker_{asset_id}",
                "timestamp": str(row["updated_at"] or utc_now_iso()),
                "currency": "INR",
                "units": units,
                "provider": "portal_stock_ticker",
                "retrieved_at": str(row["updated_at"] or utc_now_iso()),
                "close": round(float(row["current_price"]), 2),
                "completeness": "complete",
                "delay_status": "live_ticker",
            }
    except Exception:
        return None
    return None


def list_assets(include_drafts: bool = False) -> list[dict[str, Any]]:
    state = _load_state()
    report_states = state.get("report_states", {})
    items = []
    for asset_id, asset in PILOT_ASSETS.items():
        report = PILOT_REPORTS.get(asset_id)
        pub_state = report_states.get(report.report_id, report.publication_state) if report else "draft"
        if not include_drafts and pub_state != "published":
            continue
        series_list = PILOT_SERIES.get(asset_id, [])
        active_series = series_list[0] if series_list else None
        quotes = PILOT_QUOTES.get(active_series.series_id, []) if active_series else []
        live_quote = None if asset.is_fixture else _get_live_ticker_quote(asset_id, asset.units)
        latest_quote = live_quote or (quotes[-1].to_dict() if quotes else None)
        items.append({
            "asset": asset.to_dict(),
            "report": {**report.to_dict(), "publication_state": pub_state} if report else None,
            "latest_quote": latest_quote,
            "series": [s.to_dict() for s in series_list],
        })
    return items


def get_asset_bundle(asset_id: str, include_drafts: bool = False) -> Optional[dict[str, Any]]:
    asset = PILOT_ASSETS.get(asset_id)
    if not asset:
        return None
    report = PILOT_REPORTS.get(asset_id)
    state = _load_state()
    pub_state = state.get("report_states", {}).get(report.report_id, report.publication_state) if report else "draft"
    if not include_drafts and pub_state != "published":
        return None
    series_list = PILOT_SERIES.get(asset_id, [])
    primary_series = series_list[0] if series_list else None
    quotes = [q.to_dict() for q in PILOT_QUOTES.get(primary_series.series_id, [])] if primary_series else []
    live_quote = None if asset.is_fixture else _get_live_ticker_quote(asset_id, asset.units)
    if live_quote:
        quotes.append(live_quote)
    forecasts = PILOT_FORECASTS.get(asset_id, [])
    evidence = PILOT_EVIDENCE.get(asset_id, [])
    return {
        "asset": asset.to_dict(),
        "series": [s.to_dict() for s in series_list],
        "quotes": quotes,
        "forecasts": [f.to_dict() for f in forecasts],
        "evidence": [e.to_dict() for e in evidence],
        "public_news": state.get("public_news", {}).get(asset_id, {}),
        "report": {**report.to_dict(), "publication_state": pub_state} if report else None,
    }


def create_research_request(client_id: str, asset_text: str, note: str = "") -> dict[str, Any]:
    """Create a client research request. Makes zero provider calls."""
    state = _load_state(for_update=True)
    req = ResearchRequest(
        request_id=f"req_{uuid.uuid4().hex[:10]}",
        client_id=str(client_id),
        asset_text=asset_text.strip(),
        note=note.strip(),
        status="requested",
    )
    state.setdefault("requests", {})[req.request_id] = req.to_dict()
    _save_state(state)
    return req.to_dict()


def list_research_requests(client_id: Optional[str] = None) -> list[dict[str, Any]]:
    state = _load_state()
    reqs = list(state.get("requests", {}).values())
    if client_id is not None:
        reqs = [r for r in reqs if str(r.get("client_id")) == str(client_id)]
    reqs.sort(key=lambda r: r.get("created_at", ""), reverse=True)
    return reqs


def decide_research_request(request_id: str, status: str, admin_decision: str = "") -> Optional[dict[str, Any]]:
    if status not in {"under_review", "approved", "declined", "fulfilled"}:
        raise ValueError(f"Invalid request status: {status}")
    state = _load_state(for_update=True)
    req = state.get("requests", {}).get(request_id)
    if not req:
        return None
    req["status"] = status
    req["admin_decision"] = admin_decision.strip()
    req["updated_at"] = utc_now_iso()
    _save_state(state)
    return req


def set_report_publication(report_id: str, publication_state: str) -> dict[str, Any]:
    if publication_state not in {"draft", "published", "archived"}:
        raise ValueError(f"Invalid publication state: {publication_state}")
    state = _load_state(for_update=True)
    state.setdefault("report_states", {})[report_id] = publication_state
    _save_state(state)
    return {"report_id": report_id, "publication_state": publication_state}


def _principal_key(principal_type: str, principal_id: str) -> str:
    return f"{principal_type}:{principal_id}"


def get_learning_progress(principal_type: str, principal_id: str) -> dict[str, LearningProgress]:
    state = _load_state()
    raw = state.get("learning", {}).get(_principal_key(principal_type, principal_id), {})
    out: dict[str, LearningProgress] = {}
    for term_id, item in raw.items():
        out[term_id] = LearningProgress(**item)
    return out


def upsert_learning_progress(
    principal_type: str,
    principal_id: str,
    term_id: str,
    *,
    viewed: bool = False,
    saved: Optional[bool] = None,
    attempted: bool = False,
    answered_correctly: Optional[bool] = None,
    next_review_at: Optional[str] = None,
    review_stage: Optional[int] = None,
) -> dict[str, Any]:
    state = _load_state(for_update=True)
    pkey = _principal_key(principal_type, principal_id)
    user_map = state.setdefault("learning", {}).setdefault(pkey, {})
    now = utc_now_iso()
    existing = user_map.get(
        term_id,
        LearningProgress(
            principal_type=principal_type,
            principal_id=str(principal_id),
            term_id=term_id,
            version=1,
        ).to_dict(),
    )
    if viewed and not existing.get("viewed_at"):
        existing["viewed_at"] = now
    if saved is True:
        existing["saved_at"] = now
    elif saved is False:
        existing["saved_at"] = None
    if attempted:
        existing["attempted_at"] = now
    if answered_correctly is not None:
        existing["answered_correctly"] = answered_correctly
    if next_review_at is not None:
        existing["next_review_at"] = next_review_at
    if review_stage is not None:
        existing["review_stage"] = review_stage
    user_map[term_id] = existing
    _save_state(state)
    return existing

def save_public_news(updates: dict[str, list[dict[str, str]]]) -> None:
    if not updates:
        return
    state = _load_state(for_update=True)
    news = state.setdefault("public_news", {})
    for asset_id, articles in updates.items():
        news[asset_id] = {"checked_at": utc_now_iso(), "articles": articles}
    _save_state(state)


def get_market_snapshot(asset_id: str) -> Optional[dict[str, Any]]:
    row = get_db().execute(
        "SELECT payload, updated_at FROM analysis_market_snapshots WHERE asset_id = ?", (asset_id,)
    ).fetchone()
    if not row:
        return None
    snapshot = json.loads(row["payload"])
    snapshot["updated_at"] = str(row["updated_at"])
    return snapshot


def save_market_snapshot(asset_id: str, snapshot: dict[str, Any]) -> None:
    get_db().execute(
        "INSERT INTO analysis_market_snapshots (asset_id, payload, updated_at) VALUES (?, ?, ?) "
        "ON CONFLICT (asset_id) DO UPDATE SET payload = excluded.payload, updated_at = excluded.updated_at",
        (asset_id, json.dumps(snapshot), utc_now_iso()),
    )
