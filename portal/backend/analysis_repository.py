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
    items.extend(list_imported_stories(include_drafts=include_drafts))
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
    try:
        row = get_db().execute(
            "SELECT payload, updated_at FROM analysis_market_snapshots WHERE asset_id = ?", (asset_id,)
        ).fetchone()
    except Exception:
        return None
    if not row:
        return None
    snapshot = json.loads(row["payload"])
    snapshot["updated_at"] = str(row["updated_at"])
    return snapshot


def lock_research_publication() -> None:
    """Serialize publication changes without holding a lock during fetches."""
    _load_state(for_update=True)


def save_market_snapshot(asset_id: str, snapshot: dict[str, Any]) -> None:
    lock_research_publication()
    get_db().execute(
        "INSERT INTO analysis_market_snapshots (asset_id, payload, updated_at) VALUES (?, ?, ?) "
        "ON CONFLICT (asset_id) DO UPDATE SET payload = excluded.payload, updated_at = excluded.updated_at",
        (asset_id, json.dumps(snapshot), utc_now_iso()),
    )


def delete_market_snapshot(asset_id: str) -> None:
    try:
        lock_research_publication()
        get_db().execute("DELETE FROM analysis_market_snapshots WHERE asset_id = ?", (asset_id,))
    except Exception:
        pass


def stage_market_snapshot(
    asset_id: str,
    *,
    asset_name: str,
    symbol: str,
    source_label: str,
    source_url: Optional[str],
    snapshot: dict[str, Any],
    diff: list[dict[str, Any]],
) -> dict[str, Any]:
    """Stage a market snapshot update for admin HITL review without altering live stories."""
    state = _load_state(for_update=True)
    pending = state.setdefault("pending_updates", {}).setdefault("market", {})
    previous = get_market_snapshot(asset_id)
    entry = {
        "asset_id": asset_id,
        "asset_name": asset_name,
        "symbol": symbol,
        "source_label": source_label,
        "source_url": source_url,
        "staged_at": utc_now_iso(),
        "snapshot": snapshot,
        "base_updated_at": (previous or {}).get("updated_at"),
        "diff": diff,
    }
    pending[asset_id] = entry
    _save_state(state)
    return entry


def stage_briefing_review(
    briefing_id: str,
    *,
    slot: str,
    final_status: str,
    diff: list[dict[str, Any]],
    sources: list[dict[str, str]],
) -> dict[str, Any]:
    """Record a staged daily briefing for admin HITL review."""
    state = _load_state(for_update=True)
    entry = {
        "briefing_id": briefing_id,
        "slot": slot,
        "final_status": final_status,
        "staged_at": utc_now_iso(),
        "diff": diff,
        "sources": sources,
    }
    state.setdefault("pending_updates", {})["briefing"] = entry
    _save_state(state)
    return entry


def list_pending_updates() -> dict[str, Any]:
    state = _load_state()
    pending = state.get("pending_updates") or {}
    market = list((pending.get("market") or {}).values())
    market.sort(key=lambda x: x.get("staged_at", ""), reverse=True)
    briefing = pending.get("briefing")
    return {"market": market, "briefing": briefing}


def count_pending_updates() -> int:
    pending = list_pending_updates()
    runs = 0
    if refresh_ledger_available():
        runs = get_db().execute(
            "SELECT COUNT(*) AS count FROM analysis_refresh_runs WHERE publication = 'awaiting_review'"
        ).fetchone()["count"]
    return len(pending["market"]) + bool(pending["briefing"]) + runs


def _has_table(name: str) -> bool:
    db = get_db()
    if db.postgres:
        row = db.execute("SELECT to_regclass(?) IS NOT NULL AS present", (f"public.{name}",)).fetchone()
        return bool(row["present"])
    return bool(db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (name,)).fetchone())


def refresh_ledger_available() -> bool:
    return _has_table("analysis_refresh_runs")


def approve_pending_update(kind: str, target_id: str) -> bool:
    state = _load_state(for_update=True)
    pending = state.get("pending_updates") or {}
    if kind == "market":
        items = pending.get("market") or {}
        item = items.get(target_id)
        if not item:
            return False
        current = get_market_snapshot(target_id)
        if "base_updated_at" in item and item["base_updated_at"] != (current or {}).get("updated_at"):
            return False
        items.pop(target_id)
        save_market_snapshot(target_id, item["snapshot"])
        _save_state(state)
        return True
    if kind == "briefing":
        b = pending.get("briefing")
        if not b or b.get("briefing_id") != target_id:
            return False
        final_status = b.get("final_status") or "complete"
        if final_status not in {"complete", "partial"}:
            final_status = "complete"
        row = get_db().execute("SELECT payload FROM analysis_daily_briefings WHERE briefing_id = ? AND status = 'staged'",
                               (target_id,)).fetchone()
        if not row:
            return False
        stamp = utc_now_iso()
        payload = {**json.loads(row["payload"]), "published_at": stamp}
        get_db().execute("UPDATE analysis_daily_briefings SET status = ?, updated_at = ?, payload = ? WHERE briefing_id = ?",
                         (final_status, stamp, json.dumps(payload), target_id))
        pending.pop("briefing", None)
        _save_state(state)
        return True
    return False


def discard_pending_update(kind: str, target_id: str) -> bool:
    state = _load_state(for_update=True)
    pending = state.get("pending_updates") or {}
    if kind == "market":
        removed = (pending.get("market") or {}).pop(target_id, None)
        if not removed:
            return False
        _save_state(state)
        return True
    if kind == "briefing":
        b = pending.get("briefing")
        if not b or b.get("briefing_id") != target_id:
            return False
        get_db().execute("DELETE FROM analysis_daily_briefings WHERE briefing_id = ? AND status = 'staged'", (target_id,))
        pending.pop("briefing", None)
        _save_state(state)
        return True
    return False


def approve_all_pending_updates() -> int:
    pending = list_pending_updates()
    count = 0
    for item in pending["market"]:
        if approve_pending_update("market", item["asset_id"]):
            count += 1
    if pending["briefing"]:
        if approve_pending_update("briefing", pending["briefing"]["briefing_id"]):
            count += 1
    return count


def discard_all_pending_updates() -> int:
    pending = list_pending_updates()
    count = 0
    for item in pending["market"]:
        if discard_pending_update("market", item["asset_id"]):
            count += 1
    if pending["briefing"]:
        if discard_pending_update("briefing", pending["briefing"]["briefing_id"]):
            count += 1
    return count


def save_daily_briefing(briefing_id: str, slot: str, status: str, payload: dict[str, Any]) -> None:
    lock_research_publication()
    now = utc_now_iso()
    get_db().execute(
        "INSERT INTO analysis_daily_briefings (briefing_id, slot, status, payload, created_at, updated_at) "
        "VALUES (?, ?, ?, ?, ?, ?) "
        "ON CONFLICT (briefing_id) DO UPDATE SET slot = excluded.slot, status = excluded.status, "
        "payload = excluded.payload, updated_at = excluded.updated_at",
        (briefing_id, slot, status, json.dumps(payload), now, now),
    )


_PUBLISHED_BRIEFING = "status IN ('complete', 'partial')"


def get_daily_briefing(briefing_id: str, *, include_unpublished: bool = False) -> Optional[dict[str, Any]]:
    visibility = "" if include_unpublished else f" AND {_PUBLISHED_BRIEFING}"
    try:
        row = get_db().execute(
            "SELECT briefing_id, slot, status, payload, created_at, updated_at "
            f"FROM analysis_daily_briefings WHERE briefing_id = ?{visibility}",
            (briefing_id,),
        ).fetchone()
    except Exception:
        return None
    if not row:
        return None
    data = json.loads(row["payload"])
    return {
        **data,
        "briefing_id": row["briefing_id"],
        "slot": row["slot"],
        "status": row["status"],
        "created_at": str(row["created_at"]),
        "updated_at": str(row["updated_at"]),
    }


def get_latest_daily_briefing() -> Optional[dict[str, Any]]:
    try:
        row = get_db().execute(
            "SELECT briefing_id, slot, status, payload, created_at, updated_at "
            f"FROM analysis_daily_briefings WHERE {_PUBLISHED_BRIEFING} "
            "ORDER BY created_at DESC LIMIT 1"
        ).fetchone()
    except Exception:
        return None
    if not row:
        return None
    data = json.loads(row["payload"])
    return {
        **data,
        "briefing_id": row["briefing_id"],
        "slot": row["slot"],
        "status": row["status"],
        "created_at": str(row["created_at"]),
        "updated_at": str(row["updated_at"]),
    }


def list_daily_briefings(limit: int = 14, *, include_unpublished: bool = False) -> list[dict[str, Any]]:
    visibility = "" if include_unpublished else f" WHERE {_PUBLISHED_BRIEFING}"
    try:
        rows = get_db().execute(
            "SELECT briefing_id, slot, status, created_at "
            f"FROM analysis_daily_briefings{visibility} ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    except Exception:
        return []
    return [
        {
            "briefing_id": r["briefing_id"],
            "slot": r["slot"],
            "status": r["status"],
            "created_at": str(r["created_at"]),
        }
        for r in rows
    ]


def published_briefings_between(start: str, end: str) -> list[dict[str, Any]]:
    if not _has_table("analysis_daily_briefings"):
        return []
    db = get_db()
    # Collection windows also find older headlines from briefings approved much later.
    if db.postgres:
        window_start, window_end = ("(payload::jsonb #>> '{window,from}')", "(payload::jsonb #>> '{window,to}')")
    else:
        window_start, window_end = ("json_extract(payload, '$.window.from')", "json_extract(payload, '$.window.to')")
    rows = db.execute(
        "SELECT briefing_id, slot, status, created_at, updated_at, payload "
        f"FROM analysis_daily_briefings WHERE {_PUBLISHED_BRIEFING} AND "
        f"((updated_at >= ? AND updated_at < ?) OR (created_at >= ? AND created_at < ?) "
        f"OR ({window_start} < ? AND {window_end} >= ?)) "
        "ORDER BY updated_at DESC, briefing_id DESC", (start, end, start, end, end, start),
    ).fetchall()
    return [{**json.loads(row["payload"]), **{key: str(row[key]) for key in (
        "briefing_id", "slot", "status", "created_at", "updated_at")}} for row in rows]


def has_published_briefings_before(timestamp: str) -> bool:
    if not _has_table("analysis_daily_briefings"):
        return False
    db = get_db()
    window_start = "(payload::jsonb #>> '{window,from}')" if db.postgres else "json_extract(payload, '$.window.from')"
    return bool(db.execute(
        f"SELECT 1 FROM analysis_daily_briefings WHERE {_PUBLISHED_BRIEFING} AND "
        f"(created_at < ? OR NULLIF({window_start}, '') < ?) LIMIT 1",
        (timestamp, timestamp),
    ).fetchone())


def prune_daily_briefings(keep_days: int = 30) -> None:
    from datetime import datetime, timedelta, timezone
    cutoff = (datetime.now(timezone.utc) - timedelta(days=keep_days)).isoformat()
    try:
        get_db().execute(f"DELETE FROM analysis_daily_briefings WHERE NOT ({_PUBLISHED_BRIEFING}) AND created_at < ?", (cutoff,))
    except Exception:
        pass


def ensure_imported_stories_schema(db) -> None:
    """Upgrade existing SQLite imported_stock_stories tables with typed columns."""
    if getattr(db, "is_postgres", False) or "psycopg" in type(getattr(db, "connection", None)).__module__:
        return
    try:
        cols = {r["name"] for r in db.execute("PRAGMA table_info(imported_stock_stories)").fetchall()}
    except Exception:
        try:
            db.rollback()
        except Exception:
            pass
        return
    if not cols:
        return
    adds = [
        ("asset_type", "TEXT NOT NULL DEFAULT 'equity'"),
        ("instrument", "TEXT DEFAULT 'equity'"),
        ("currency", "TEXT DEFAULT 'INR'"),
        ("quote_unit", "TEXT DEFAULT '₹ / share'"),
        ("chapter_count", "INTEGER NOT NULL DEFAULT 12"),
        ("identity_key", "TEXT"),
    ]
    for col, ddl in adds:
        if col not in cols:
            db.execute(f"ALTER TABLE imported_stock_stories ADD COLUMN {col} {ddl}")
    db.execute(
        """UPDATE imported_stock_stories
           SET identity_key = COALESCE(identity_key, asset_type || ':' || normalized_name || ':' || COALESCE(listing, ''))
           WHERE identity_key IS NULL"""
    )
    db.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_imported_stock_stories_identity_key ON imported_stock_stories (identity_key)"
    )
    db.commit()


def save_imported_story(
    *,
    asset_id: str,
    stock_name: str,
    normalized_name: str,
    listing: str,
    raw_markdown: str,
    story_payload: dict[str, Any],
    summary_payload: dict[str, Any],
    publication_state: str = "published",
    asset_type: str = "equity",
    instrument: str = "equity",
    currency: str = "INR",
    quote_unit: str = "₹ / share",
    chapter_count: int = 12,
    identity_key: Optional[str] = None,
    explicit_edit: bool = False,
    expected_updated_at: Optional[str] = None,
) -> dict[str, Any]:
    """Persist or update an imported stock/commodity story atomically."""
    from flask import has_app_context
    if not has_app_context():
        raise RuntimeError("Database persistence requires a Flask app context.")
    from portal.backend.database import get_db

    db = get_db()
    ensure_imported_stories_schema(db)
    lock_research_publication()
    now = utc_now_iso()
    pub_at = now if publication_state == "published" else None
    ikey = identity_key or f"{asset_type}:{instrument}:{normalized_name}:{listing}"

    if explicit_edit:
        existing = db.execute(
            "SELECT asset_id, updated_at FROM imported_stock_stories WHERE asset_id = ?",
            (asset_id,),
        ).fetchone()
        if not existing:
            raise KeyError("Imported story not found for edit.")
        if expected_updated_at and existing["updated_at"] != expected_updated_at:
            raise ValueError("Stale edit: this story was updated elsewhere. Reload before saving.")
        target_id = existing["asset_id"]
        db.execute(
            """UPDATE imported_stock_stories
               SET stock_name = ?, normalized_name = ?, listing = ?, asset_type = ?,
                   instrument = ?, currency = ?, quote_unit = ?, chapter_count = ?,
                   publication_state = ?, raw_markdown = ?, story_payload = ?,
                   summary_payload = ?, updated_at = ?, published_at = COALESCE(?, published_at)
               WHERE asset_id = ?""",
            (
                stock_name, normalized_name, listing, asset_type,
                instrument, currency, quote_unit, chapter_count,
                publication_state, raw_markdown, json.dumps(story_payload),
                json.dumps(summary_payload), now, pub_at, target_id,
            ),
        )
    else:
        existing = db.execute(
            "SELECT asset_id, raw_markdown FROM imported_stock_stories WHERE identity_key = ? OR asset_id = ?",
            (ikey, asset_id),
        ).fetchone()
        if existing:
            target_id = existing["asset_id"]
            if existing["raw_markdown"] == raw_markdown:
                return {"asset_id": target_id, "publication_state": publication_state, "updated_at": now, "idempotent": True}
            db.execute(
                """UPDATE imported_stock_stories
                   SET stock_name = ?, normalized_name = ?, listing = ?, asset_type = ?,
                       instrument = ?, currency = ?, quote_unit = ?, chapter_count = ?,
                       publication_state = ?, raw_markdown = ?, story_payload = ?,
                       summary_payload = ?, updated_at = ?, published_at = COALESCE(?, published_at)
                   WHERE asset_id = ?""",
                (
                    stock_name, normalized_name, listing, asset_type,
                    instrument, currency, quote_unit, chapter_count,
                    publication_state, raw_markdown, json.dumps(story_payload),
                    json.dumps(summary_payload), now, pub_at, target_id,
                ),
            )
        else:
            target_id = asset_id
            db.execute(
                """INSERT INTO imported_stock_stories
                   (asset_id, stock_name, normalized_name, listing, asset_type,
                    instrument, currency, quote_unit, chapter_count, identity_key,
                    publication_state, raw_markdown, story_payload, summary_payload,
                    created_at, updated_at, published_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    target_id, stock_name, normalized_name, listing, asset_type,
                    instrument, currency, quote_unit, chapter_count, ikey,
                    publication_state, raw_markdown, json.dumps(story_payload),
                    json.dumps(summary_payload), now, now, pub_at,
                ),
            )
    db.commit()
    return {"asset_id": target_id, "publication_state": publication_state, "updated_at": now}


def get_imported_story(asset_id: str, include_drafts: bool = False, *, exact: bool = False) -> Optional[dict[str, Any]]:
    try:
        from flask import has_app_context
        if not has_app_context():
            return None
        from portal.backend.database import get_db
        db = get_db()
        where = "asset_id = ?" if exact else "asset_id = ? OR normalized_name = ?"
        params = (asset_id,) if exact else (asset_id, asset_id.replace("-", " "))
        row = db.execute(f"SELECT * FROM imported_stock_stories WHERE {where}", params).fetchone()
        if not row:
            return None
        if not include_drafts and row["publication_state"] != "published":
            return None
        return {
            "asset_id": row["asset_id"],
            "stock_name": row["stock_name"],
            "normalized_name": row["normalized_name"],
            "listing": row["listing"],
            "publication_state": row["publication_state"],
            "raw_markdown": row["raw_markdown"],
            "story": json.loads(row["story_payload"]),
            "summary": json.loads(row["summary_payload"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "published_at": row["published_at"],
        }
    except Exception:
        return None


def delete_imported_story(asset_id: str) -> bool:
    """Delete an imported story by asset_id."""
    db = get_db()
    ensure_imported_stories_schema(db)
    lock_research_publication()
    cur = db.execute("DELETE FROM imported_stock_stories WHERE asset_id = ?", (asset_id,))
    db.commit()
    return cur.rowcount > 0


def list_imported_stories(include_drafts: bool = False) -> list[dict[str, Any]]:
    try:
        from flask import has_app_context
        if not has_app_context():
            return []
        from portal.backend.database import get_db
        db = get_db()
        if include_drafts:
            rows = db.execute("SELECT * FROM imported_stock_stories ORDER BY updated_at DESC").fetchall()
        else:
            rows = db.execute(
                "SELECT * FROM imported_stock_stories WHERE publication_state = 'published' ORDER BY updated_at DESC"
            ).fetchall()
        out = []
        for r in rows:
            summary = json.loads(r["summary_payload"])
            cols = r.keys() if hasattr(r, "keys") else ()
            atype = r["asset_type"] if "asset_type" in cols else summary.get("asset_type", "equity")
            curr = r["currency"] if "currency" in cols else summary.get("currency", "INR")
            qunit = r["quote_unit"] if "quote_unit" in cols else summary.get("quote_unit", "₹ / share")
            ch_count = r["chapter_count"] if "chapter_count" in cols else summary.get("chapter_count", 12)
            out.append({
                "asset": {
                    "asset_id": r["asset_id"],
                    "name": r["stock_name"],
                    "asset_type": atype,
                    "industry": summary.get("industry", ""),
                    "exchange": r["listing"] or "NSE/BSE",
                    "currency": curr,
                    "units": qunit,
                    "chapter_count": ch_count,
                    "ipo": summary.get("ipo"),
                    "is_imported": True,
                    "is_fixture": False,
                },
                "report": {
                    "report_id": f"rep_{r['asset_id']}",
                    "asset_id": r["asset_id"],
                    "summary": summary.get("hook", ""),
                    "publication_state": r["publication_state"],
                    "published_at": r["published_at"] or r["updated_at"],
                    "cutoff": summary.get("research_date", r["updated_at"]),
                },
                "latest_quote": None,
                "series": [],
            })
        return out
    except Exception:
        return []


def get_admin_signals() -> dict[str, Any]:
    """Return persisted admin-only Gemini buy/sell signals and prediction history."""
    try:
        from flask import has_app_context
        if not has_app_context():
            return {"latest": {}, "history": [], "generated_at": None, "model": None}
        state = _load_state()
        raw = state.get("admin_signals") or {}
        return {
            "latest": dict(raw.get("latest") or {}),
            "history": list(raw.get("history") or []),
            "generated_at": raw.get("generated_at"),
            "model": raw.get("model"),
        }
    except Exception:
        return {"latest": {}, "history": [], "generated_at": None, "model": None}


def save_admin_signals_batch(
    signals: list[dict[str, Any]],
    *,
    generated_at: str,
    model: str,
    max_history: int = 300,
) -> dict[str, Any]:
    """Persist new admin-only Gemini predictions in analysis_portal_state."""
    state = _load_state(for_update=True)
    current = state.get("admin_signals") or {"latest": {}, "history": []}
    latest = dict(current.get("latest") or {})
    history = list(current.get("history") or [])

    for row in signals:
        aid = row.get("asset_id")
        if not aid:
            continue
        latest[aid] = row
        history.insert(0, dict(row))

    state["admin_signals"] = {
        "latest": latest,
        "history": history[:max_history],
        "generated_at": generated_at,
        "model": model,
    }
    _save_state(state)
    return state["admin_signals"]


def set_admin_signal_outcome(signal_id: str, outcome: Optional[str]) -> bool:
    """Record or clear an admin manual evaluation ('correct', 'wrong', or None) for a signal."""
    clean = outcome if outcome in {"correct", "wrong"} else None
    state = _load_state(for_update=True)
    current = state.get("admin_signals") or {}
    latest = dict(current.get("latest") or {})
    history = list(current.get("history") or [])
    changed = False

    for aid, row in list(latest.items()):
        if row.get("signal_id") == signal_id:
            updated = dict(row)
            updated["outcome"] = clean
            latest[aid] = updated
            changed = True

    for idx, row in enumerate(history):
        if row.get("signal_id") == signal_id:
            updated = dict(row)
            updated["outcome"] = clean
            history[idx] = updated
            changed = True

    if changed:
        current["latest"] = latest
        current["history"] = history
        state["admin_signals"] = current
        _save_state(state)
    return changed
