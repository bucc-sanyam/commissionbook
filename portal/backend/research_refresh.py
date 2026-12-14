"""Durable, private candidates for a combined market and news refresh."""

import json
import time
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import httpx

from portal.backend import analysis_market as market, analysis_repository as repo, daily_briefing as news
from portal.backend.database import get_db
from portal.backend.research_stories import STORIES
from stock_analysis.news import GeminiError
from stock_analysis.providers.public_data import NEWS_QUERIES, discover_news

MAX_ATTEMPTS = 3
LEASE_SECONDS = 70


def _now():
    return datetime.now(timezone.utc)


def _row(run_id):
    row = get_db().execute("SELECT * FROM analysis_refresh_runs WHERE run_id = ?", (run_id,)).fetchone()
    return {**dict(row), "data": json.loads(row["payload"])} if row else None


def _stories():
    versions, configs = {}, {}
    for item in repo.list_assets():
        asset_id = item["asset"]["asset_id"]
        imported = repo.get_imported_story(asset_id, exact=True) if asset_id not in STORIES else None
        story = (imported or {}).get("story")
        versions[asset_id] = imported["updated_at"] if imported else item["report"]["published_at"]
        configs[asset_id] = market.market_config_for(asset_id, story)
    return versions, configs


def _summary(run, part=None):
    data = run["data"]
    response = {"run_id": run["run_id"], "slot": run["slot"], "publication": run["publication"],
                "window": data["window"], "expected": len(data["versions"]),
                "intended_at": data["intended_at"], "started_at": run["created_at"],
                "finished_at": data.get("finished_at"), "stages": data["stages"]}
    briefing = data.get("briefing") or {}
    incomplete = any(stage["failed"] or stage["remaining"] for stage in data["stages"].values())
    response["processing"] = ("working" if run["publication"] == "working" else "degraded" if incomplete
                              or briefing.get("status") != "complete" else "complete")
    if part == "briefing":
        response.update(status="staged" if run["publication"] == "awaiting_review" else briefing.get("status", "failed"),
                        briefing_id=run["run_id"], assets=len(briefing.get("assets", {})),
                        failed=briefing.get("failed", []), remaining=briefing.get("remaining", []))
    elif part:
        selected = ("indices", "market", "links") if part == "all" else (part,)
        response.update(part=part, failed=[])
        for stage in selected:
            progress = data["stages"][stage]
            response["failed"].extend(progress["failed"])
            if stage == "links":
                response["completed"] = len(progress["refreshed"])
            else:
                response.update({f"{stage}_{key}": value for key, value in progress.items()})
    return response


def scheduled_health():
    """Report expected slots from the clock even if no worker started."""
    now = _now().astimezone(market.IST)
    rows = get_db().execute(
        "SELECT run_id FROM analysis_refresh_runs WHERE trigger = 'cron' AND created_at >= ?",
        ((now - timedelta(days=8)).isoformat(),),
    ).fetchall()
    runs = [_row(row["run_id"]) for row in rows]
    result = []
    for slot, hour in (("pre_open", 7), ("post_close", 16)):
        expected = now.replace(hour=hour, minute=30, second=0, microsecond=0)
        if expected > now:
            expected -= timedelta(days=1)
        while slot == "post_close" and expected.weekday() >= 5:
            expected -= timedelta(days=1)
        match = max((run for run in runs if run and run["slot"] == slot and datetime.fromisoformat(
            run["data"]["intended_at"]
        ) == expected), key=lambda run: run["updated_at"], default=None)
        due = now > expected + timedelta(minutes=15)
        status = "missing" if due else "due"
        state = {}
        if match:
            state = _summary(match)
            published = ((match["data"].get("briefing") or {}).get("refresh") or {}).get("published_at")
            if state["publication"] == "published" and published and state["processing"] == "complete":
                status = "late" if datetime.fromisoformat(published) > expected + timedelta(minutes=15) else "on_time"
            else:
                status = "overdue" if due and state["publication"] == "working" else state["publication"]
                if status == "published":
                    status = "degraded"
        result.append({**state, "slot": slot, "expected_at": expected.isoformat(), "status": status})
    return result


def start(slot, trigger, *, key=None, intended_at=None):
    now = _now()
    intended = now
    if intended_at:
        try:
            intended = datetime.fromisoformat(intended_at).astimezone(timezone.utc)
            if not now - timedelta(days=2) <= intended <= now + timedelta(minutes=5):
                raise ValueError
        except (ValueError, TypeError):
            return {"error": "invalid_intended_time"}, 400
    db = get_db()
    repo.lock_research_publication()
    db.execute("DELETE FROM analysis_refresh_runs WHERE created_at < ?", ((now - timedelta(days=30)).isoformat(),))
    recent = db.execute(
        "SELECT run_id, created_at, publication, payload FROM analysis_refresh_runs "
        "WHERE trigger = ? AND slot = ? ORDER BY created_at DESC", (trigger, slot),
    ).fetchall()
    for row in recent:
        if key and json.loads(row["payload"]).get("request_key") == key:
            return _summary(_row(row["run_id"])), 200
        if trigger == "admin" and row["publication"] in {"working", "awaiting_review"}:
            if now - datetime.fromisoformat(row["created_at"]) < timedelta(hours=2):
                return _summary(_row(row["run_id"])), 200
    if trigger == "admin" and recent:
        age = (now - datetime.fromisoformat(recent[0]["created_at"])).total_seconds()
        if 0 <= age < news.COOLDOWN_SECONDS:
            return {"error": "cooldown", "retry_after_seconds": int(news.COOLDOWN_SECONDS - age) + 1}, 429
    versions, configs = _stories()
    targets = {"market": list(versions) if slot != "pre_open" else [],
               "indices": list(market.INDEX_FEEDS),
               "links": [aid for aid in versions if aid in NEWS_QUERIES]
               if trigger == "cron" and slot != "pre_open" else []}
    snapshots = {aid: repo.get_market_snapshot(aid) for aid in [*versions, *market.INDEX_FEEDS]}
    config = news.briefing_config()
    previous = repo.get_latest_daily_briefing()
    data = {"request_key": key, "intended_at": intended.isoformat(),
            "business_date": intended.astimezone(market.IST).date().isoformat(), "versions": versions,
            "window": {"from": (now - timedelta(hours=config.window_hours)).isoformat(), "to": now.isoformat()},
            "configs": configs, "base": snapshots, "candidates": {}, "links": {}, "attempts": {},
            "prior_briefing": (previous or {}).get("briefing_id"),
            "stages": {stage: {"refreshed": [], "unchanged": [], "failed": [], "skipped": [],
                               "skip_reasons": {}, "remaining": ids} for stage, ids in targets.items()}}
    run_id = uuid4().hex
    db.execute(
        "INSERT INTO analysis_refresh_runs(run_id, trigger, slot, created_at, updated_at, publication, payload) "
        "VALUES (?, ?, ?, ?, ?, 'working', ?)",
        (run_id, trigger, slot, now.isoformat(), now.isoformat(), json.dumps(data)),
    )
    return _summary(_row(run_id)), 200


def _price_candidate(part, asset_id, data):
    if part == "market":
        snapshot = market.build_feed_snapshot(data["configs"][asset_id])
        symbol = data["configs"][asset_id]["symbol"]
    else:
        symbol = market.INDEX_FEEDS[asset_id]["symbol"]
        chart = market.fetch_index_chart(symbol, range_str="1y", interval="1d")
        if chart.get("status") != "ok":
            raise ValueError("index unavailable")
        snapshot = market.build_index_snapshot(asset_id, chart)
    if snapshot.get("symbol") != symbol:
        raise ValueError("provider symbol mismatch")
    base = data["base"][asset_id]
    if base and base.get("symbol") == symbol and snapshot["last"]["date"] < base["last"]["date"]:
        raise ValueError("observation predates the published snapshot")
    return snapshot


def _refresh_part(part, data, deadline):
    progress = data["stages"][part]
    attempts = data["attempts"].setdefault(part, {})
    queue = sorted(set(progress["remaining"] + progress["failed"]), key=lambda aid: (attempts.get(aid, 0), aid))
    for asset_id in queue:
        if time.monotonic() >= deadline - 6:
            break
        if attempts.get(asset_id, 0) >= MAX_ATTEMPTS:
            continue
        if asset_id in progress["remaining"]:
            progress["remaining"].remove(asset_id)
        if asset_id in progress["failed"]:
            progress["failed"].remove(asset_id)
        attempts[asset_id] = attempts.get(asset_id, 0) + 1
        if part == "market" and not data["configs"][asset_id]:
            progress["skipped"].append(asset_id)
            progress["skip_reasons"][asset_id] = "no_price_feed"
            continue
        try:
            if part == "links":
                data["links"][asset_id] = discover_news(asset_id, timeout=min(5, deadline - time.monotonic()))
            else:
                candidate = _price_candidate(part, asset_id, data)
                base = data["base"][asset_id] or {}
                ignored = {"updated_at", "retrieved_at"}
                if {k: v for k, v in candidate.items() if k not in ignored} == {
                    k: v for k, v in base.items() if k not in ignored
                }:
                    progress["unchanged"].append(asset_id)
                    continue
                data["candidates"][asset_id] = candidate
            progress["refreshed"].append(asset_id)
        except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError):
            progress["failed"].append(asset_id)


def _build_news(run, started):
    data = run["data"]
    config = news.briefing_config()
    if not config.enabled:
        data["attempts"]["briefing"] = MAX_ATTEMPTS
        data["briefing"] = {"status": "failed", "failed": [{"scope": "market_and_news", "code": "gemini_not_configured"}],
                            "remaining": list(data["versions"])}
        return "gemini_not_configured"
    if data["attempts"].get("briefing", 0) >= MAX_ATTEMPTS:
        return None
    if _stories()[0] != data["versions"]:
        run["publication"] = "superseded"
        return "research_changed"
    snapshots = {**data["base"], **data["candidates"]}
    data["price_inputs"] = {aid: ("refreshed" if aid in data["candidates"] else
                                   "stored" if snap else "unavailable") for aid, snap in snapshots.items()}
    assets = news.asset_contexts(snapshots=snapshots)
    indices = news.index_contexts(snapshots=snapshots)
    now, since = (datetime.fromisoformat(data["window"][bound]) for bound in ("to", "from"))
    data["attempts"]["briefing"] = data["attempts"].get("briefing", 0) + 1
    try:
        collection_status = (data.get("collected") or {}).get("status") or {}
        retry_collection = collection_status.get("google_news") in {"incomplete", "unavailable"}
        if "collected" not in data or retry_collection:
            data["collected"] = news.collect_briefing_inputs(
                assets, now=now, since=since, started=started, previous=data.get("collected"),
            )
        data["briefing"] = news.generate_briefing(
            run["slot"], now=now, since=since, started=started, config=config, assets=assets, indices=indices,
            existing=data.get("briefing"), collected=data["collected"],
        )
    except (GeminiError, httpx.HTTPError) as exc:
        code = exc.code if isinstance(exc, GeminiError) else "network_error"
        data.setdefault("briefing", {"status": "failed", "remaining": list(data["versions"])})
        data["briefing"]["failed"] = [{"scope": "market_and_news", "code": code}]
        return code
    data["briefing"]["refresh"] = {key: data[key] for key in ("business_date", "intended_at", "price_inputs")}
    data["briefing"]["generated_at"] = _now().isoformat()
    return None


def _publish(run):
    data = run["data"]
    repo.lock_research_publication()
    latest = repo.get_latest_daily_briefing() or {}
    if run["trigger"] == "cron" and (latest.get("refresh") or {}).get("intended_at", "") > data["intended_at"]:
        return False
    if latest.get("briefing_id") != data["prior_briefing"] or _stories()[0] != data["versions"]:
        return False
    for aid, base in data["base"].items():
        current = repo.get_market_snapshot(aid)
        if current == base:
            continue
        # Equivalent inputs can be re-fetched by the independent index worker.
        keys = ("symbol", "last", "unit", "is_proxy", "returns")
        if aid in data["candidates"] or any((current or {}).get(k) != (base or {}).get(k) for k in keys):
            return False
    for aid, snapshot in data["candidates"].items():
        repo.save_market_snapshot(aid, snapshot)
    repo.save_public_news(data["links"])
    briefing = data.get("briefing") or {}
    if briefing.get("status") in {"partial", "complete"}:
        briefing["refresh"]["published_at"] = _now().isoformat()
        repo.save_daily_briefing(run["run_id"], run["slot"], briefing["status"], briefing)
        repo.prune_daily_briefings()
    return True


def resume(run_id, trigger, part, *, slot=None):
    started = time.monotonic()
    run = _row(run_id)
    if not run or run["trigger"] != trigger or (slot and run["slot"] != slot):
        return {"error": "refresh_not_found"}, 404
    if run["publication"] != "working":
        return _summary(run, part), 200
    db = get_db()
    claim = uuid4().hex
    now = int(time.time())
    locked = db.execute(
        "UPDATE analysis_refresh_runs SET claim = ?, lease_until = ? "
        "WHERE run_id = ? AND publication = 'working' AND lease_until <= ? RETURNING run_id",
        (claim, now + LEASE_SECONDS, run_id, now),
    ).fetchone()
    db.commit()
    if not locked:
        return {"error": "refresh_in_progress", "run_id": run_id}, 409
    run = _row(run_id)
    data = run["data"]
    error = None
    if part == "briefing":
        error = _build_news(run, started)
    else:
        for stage in (("indices", "market", "links") if part == "all" else (part,)):
            _refresh_part(stage, data, started + news.BUDGET_SECONDS)
    if part == "briefing" and run["publication"] == "working":
        result = data.get("briefing") or {}
        if result.get("status") == "complete" or data["attempts"].get("briefing", 0) >= MAX_ATTEMPTS:
            data["finished_at"] = _now().isoformat()
            if result.get("status") not in {"complete", "partial"} and not (data["candidates"] or data["links"]):
                run["publication"] = "failed"
            elif trigger == "admin":
                run["publication"] = "awaiting_review"
            else:
                run["publication"] = "published" if _publish(run) else "superseded"
    updated = db.execute(
        "UPDATE analysis_refresh_runs SET publication = ?, payload = ?, updated_at = ?, claim = NULL, lease_until = 0 "
        "WHERE run_id = ? AND claim = ? RETURNING run_id",
        (run["publication"], json.dumps(data), _now().isoformat(), run_id, claim),
    ).fetchone()
    if not updated:
        db.rollback()
        return {"error": "refresh_lease_expired"}, 409
    db.commit()
    return {**_summary(run, part), **({"error": error} if error else {})}, 503 if error else 200


def pending_runs():
    rows = get_db().execute(
        "SELECT run_id, created_at, payload FROM analysis_refresh_runs "
        "WHERE trigger = 'admin' AND publication = 'awaiting_review' ORDER BY created_at DESC LIMIT 14"
    ).fetchall()
    result = []
    latest = repo.get_latest_daily_briefing()
    for row in rows:
        data = json.loads(row["payload"])
        briefing = data.get("briefing") or {}
        diff, sources = news._briefing_diff_and_sources(latest, briefing)
        changes = []
        for aid, candidate in data["candidates"].items():
            changes.append({
                "asset_id": aid, "symbol": candidate.get("symbol"), "is_proxy": candidate.get("is_proxy"),
                "label": candidate.get("label"), "source_label": candidate.get("source"),
                "source_url": market.source_url_for_symbol(candidate.get("symbol")),
                "diff": market.build_market_diff(data["base"].get(aid), candidate),
            })
        result.append({"run_id": row["run_id"], "created_at": row["created_at"], "diff": diff, "sources": sources,
                       "briefing": {**briefing, "briefing_id": row["run_id"]} if briefing else None,
                       "markets": changes})
    return result


def review(run_id, *, approve):
    repo.lock_research_publication()
    run = _row(run_id)
    if not run or run["trigger"] != "admin" or run["publication"] != "awaiting_review":
        return {"error": "pending_run_not_found"}, 404
    if approve and not _publish(run):
        return {"error": "newer_data_available"}, 409
    gate = "published" if approve else "discarded"
    get_db().execute(
        "UPDATE analysis_refresh_runs SET publication = ?, updated_at = ? WHERE run_id = ?",
        (gate, _now().isoformat(), run_id),
    )
    return {"run_id": run_id, "publication": gate}, 200
