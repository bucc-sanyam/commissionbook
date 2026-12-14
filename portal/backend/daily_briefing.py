"""Portal persistence and explicit input adapter for the independent news engine."""
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import uuid4
import re
import time

import httpx

from portal.backend import analysis_repository as repo
from portal.backend.analysis_market import INDEX_FEEDS, IST, market_config_for
from portal.backend.research_profiles import RESEARCH_PROFILES
from portal.backend.research_stories import STORIES
from stock_analysis.news import AssetContext, BriefingConfig, GeminiError, IndexContext, NewsItem, build_daily_briefing, collect_news
from stock_analysis.news.feeds import discover_gdelt
from stock_analysis.news.sources import FEEDS

SLOTS = {"pre_open": "Pre-open briefing", "post_close": "Post-close briefing", "manual": "Manual update"}
COOLDOWN_SECONDS = 600
BUDGET_SECONDS = 50
COLLECT_SECONDS = 20          # discovery plus feeds; the rest of the budget is kept for Gemini


def briefing_config():
    return BriefingConfig.from_env()


def _price(asset_id, story=None, *, snapshots=None):
    snap = repo.get_market_snapshot(asset_id) if snapshots is None else snapshots.get(asset_id)
    if not snap:
        return None, None
    if story is not None:
        config = market_config_for(asset_id, story)
        if not config or config["symbol"] != snap.get("symbol"):
            return None, None
    last = snap.get("last") or {}
    close, day = last.get("close"), last.get("date")
    if not isinstance(close, (int, float)) or not day:
        return None, None
    note = f"{close:,.2f} {snap.get('unit', '')} close on {day} ({snap.get('label', '')}{' · proxy' if snap.get('is_proxy') else ''})"
    change = (snap.get("returns") or {}).get("1m")
    return note, f"{change:+.1f}% over one month" if isinstance(change, (int, float)) else None


def asset_contexts(*, snapshots=None):
    contexts = []
    for item in repo.list_assets():
        asset = item["asset"]
        asset_id = asset["asset_id"]
        curated = STORIES.get(asset_id)
        imported = None if curated else repo.get_imported_story(asset_id, exact=True)
        story = curated or (imported or {}).get("story") or {}
        if not story:
            continue
        blocks = [b for chapter in story.get("chapters", []) for b in chapter.get("blocks", [])]
        verdict = next((b for b in blocks if b.get("type") == "verdict"), {})
        drivers = (story.get("optimism") or verdict.get("optimism") or [])[:2] + (story.get("caution") or verdict.get("caution") or [])[:2]
        if asset.get("asset_type") == "commodity":
            driver_block = next((b for b in blocks if b.get("type") == "drivers"), {})
            rows = driver_block.get("rows") or []
            if rows:
                drivers = [f"{r.get('driver', '')}: {r.get('reading', '')}" for r in rows]
            elif curated:
                chapter = next((c for c in story.get("chapters", []) if c.get("id") == "drivers"), {})
                drivers = [r[0] for r in chapter.get("drivers", [])]
        profile = RESEARCH_PROFILES.get(asset_id) or {}
        watch = [profile["watch"]] if profile.get("watch") else verdict.get("watch", [])
        listing = story.get("listing", "")
        keywords = story.get("news_keywords") or (story.get("tracking") or {}).get("news_keywords") or [asset["name"], listing.partition(":")[2].strip()]
        price, move = _price(asset_id, None if curated else story, snapshots=snapshots)
        contexts.append(AssetContext(asset_id, asset["name"], asset.get("asset_type", "equity"),
                                     story.get("industry", ""), tuple(k for k in keywords if k),
                                     " ".join(story.get("hook", "").split()[:60]), tuple(drivers[:5]), tuple(watch[:5]), price, move))
    return contexts


def index_contexts(*, snapshots=None):
    out = []
    for index_id, config in INDEX_FEEDS.items():
        price, move = _price(index_id, snapshots=snapshots)
        out.append(IndexContext(index_id, config["label"], price, move))
    return out


def _briefing_diff_and_sources(old_briefing: Optional[dict], new_briefing: dict) -> tuple[list[dict], list[dict]]:
    diff: list[dict] = []
    old_mkt = ((old_briefing or {}).get("market") or {}).get("summary")
    new_mkt = (new_briefing.get("market") or {}).get("summary")
    if new_mkt:
        diff.append({"field": "Market summary", "old": old_mkt, "new": new_mkt, "changed": old_mkt != new_mkt})
    old_assets = (old_briefing or {}).get("assets") or {}
    new_assets = new_briefing.get("assets") or {}
    for aid, assessment in new_assets.items():
        prev = old_assets.get(aid) or {}
        old_val = f"{prev.get('label', '')}: {prev.get('summary', '')}".strip(": ") if prev else None
        new_val = f"{assessment.get('label', '')}: {assessment.get('summary', '')}".strip(": ")
        diff.append({"field": aid, "old": old_val, "new": new_val, "changed": old_val != new_val})
    items_map = new_briefing.get("items") or {}
    cited_ids: list[str] = []
    old_events = {event["key"]: event for event in ((old_briefing or {}).get("important_news") or {}).get("events", ())}
    for event in (new_briefing.get("important_news") or {}).get("events", ()):
        previous = old_events.get(event["key"])
        diff.append({"field": event["category"].title() + " headline",
                     "old": (previous or {}).get("title"), "new": event["title"], "changed": previous != event})
        cited_ids.extend(event["item_ids"])
    for row in (new_briefing.get("market") or {}).get("key_items") or []:
        if row.get("item_id"):
            cited_ids.append(row["item_id"])
    for assessment in new_assets.values():
        cited_ids.extend(assessment.get("item_ids") or [])
    seen: set[str] = set()
    sources: list[dict] = []
    for iid in cited_ids:
        if iid in seen or iid not in items_map:
            continue
        seen.add(iid)
        it = items_map[iid]
        if it.get("url"):
            sources.append({"title": it.get("title") or it["url"], "source": it.get("source") or "", "url": it["url"]})
    return diff, sources


def run_daily_briefing(slot, *, resume=False, now=None, stage=False):
    config = briefing_config()
    if not config.enabled:
        return {"status": "failed", "error": "gemini_not_configured", "failed": ["gemini_not_configured"], "remaining": []}, 503
    now = now or datetime.now(timezone.utc)
    started = time.monotonic()
    local = now.astimezone(IST)
    briefing_id = f"{local:%Y-%m-%d}-{slot}" + (f"-{local:%H%M}" if slot == "manual" else "")
    if stage:
        briefing_id += "-review"
    latest = repo.get_latest_daily_briefing()
    existing = None
    if resume:
        if slot == "manual":
            history = repo.list_daily_briefings(include_unpublished=True)
            candidate = next((r for r in history if r["slot"] == slot
                              and r["briefing_id"].startswith(f"{local:%Y-%m-%d}-manual-")
                              and r["briefing_id"].endswith("-review") == stage), None)
            if candidate:
                briefing_id = candidate["briefing_id"]
        existing = repo.get_daily_briefing(briefing_id, include_unpublished=True)
        if existing and existing["status"] == "complete":
            return {"status": "complete", "briefing_id": briefing_id, "assets": len(existing["assets"]),
                    "failed": [], "remaining": []}, 200
        if existing and existing["status"] == "partial":
            briefing_id += f"-{uuid4().hex[:8]}"
    if not resume and latest:
        try:
            age = (now - datetime.fromisoformat(latest["created_at"])).total_seconds()
            if 0 <= age < COOLDOWN_SECONDS:
                return {"status": "failed", "error": "cooldown", "retry_after_seconds": int(COOLDOWN_SECONDS - age) + 1,
                        "failed": ["cooldown"], "remaining": []}, 429
        except (ValueError, TypeError):
            pass
    if not resume and repo.get_daily_briefing(briefing_id, include_unpublished=True):
        suffix = f"-{uuid4().hex[:8]}"
        briefing_id = briefing_id.removesuffix("-review") + suffix + ("-review" if stage else "")
    since = now - timedelta(hours=config.window_hours)
    previous = (existing or {}).get("window", {}).get("from") if existing else (latest or {}).get("window", {}).get("to")
    if previous:
        try:
            parsed = datetime.fromisoformat(previous)
            if now - timedelta(hours=72) <= parsed <= now:
                # Always keep at least 24h of market/world feeds so after-hours refreshes don't empty the window.
                since = min(parsed, now - timedelta(hours=24))
        except (ValueError, TypeError):
            pass
    try:
        result = generate_briefing(slot, now=now, since=since, started=started,
                                  config=config, assets=asset_contexts(), indices=index_contexts(), existing=existing)
    except (GeminiError, httpx.HTTPError) as exc:
        code = exc.code if isinstance(exc, GeminiError) else "network_error"
        return {"status": "failed", "error": code, "failed": [code], "remaining": []}, 503
    if stage and result["status"] in {"complete", "partial"}:
        final_status = result["status"]
        repo.save_daily_briefing(briefing_id, slot, "staged", result)
        diff, sources = _briefing_diff_and_sources(latest, result)
        repo.stage_briefing_review(briefing_id, slot=slot, final_status=final_status, diff=diff, sources=sources)
    else:
        repo.save_daily_briefing(briefing_id, slot, result["status"], result)
    repo.prune_daily_briefings()
    if result["status"] == "failed":
        # The request hook rolls back non-2xx responses; keep failed progress so resume can retry it.
        from portal.backend.database import get_db
        get_db().commit()
    return {"status": "staged" if (stage and result["status"] in {"complete", "partial"}) else result["status"],
            "briefing_id": briefing_id, "assets": len(result["assets"]),
            "remaining": result["remaining"], "failed": result["failed"]}, (503 if result["status"] == "failed" else 200)


def collect_briefing_inputs(assets, *, now, since, started, previous=None):
    from concurrent.futures import ThreadPoolExecutor
    diagnostics = {}
    items, status = [], {}
    keywords = ["Nifty 50", "Bank Nifty", "Indian stock market"] + [k for a in assets for k in a.keywords[:2]]
    try:
        with ThreadPoolExecutor(max_workers=1) as pool:
            discovery = pool.submit(discover_gdelt, keywords, now=now, timeout=12,
                                    deadline=started + COLLECT_SECONDS, report=diagnostics,
                                    rotate=now.astimezone(IST).toordinal(),
                                    completed=((previous or {}).get("discovery") or {}).get("completed", ()))
            items, status = collect_news(FEEDS, now=now, since=since, deadline=started + COLLECT_SECONDS)
            extra = discovery.result()
        discovered, _ = collect_news([], now=now, since=since, extra=extra)
        status["google_news"] = "incomplete" if diagnostics.get("deferred") or diagnostics.get("unavailable") else f"ok:{len(discovered)}"
    except (httpx.HTTPError, ValueError, TypeError, AttributeError):
        discovered = []
        status["google_news"] = "unavailable"
    accumulated = list((previous or {}).get("items", ()))
    known = {item["fingerprint"] for item in accumulated}
    titles = {"".join(c for c in item["title"].casefold() if c.isalnum()) for item in accumulated}
    for item in [*items, *discovered]:
        title = "".join(c for c in item.title.casefold() if c.isalnum())
        if item.fingerprint not in known and title not in titles:
            accumulated.append({**asdict(item), "item_id": f"N{len(accumulated)+1}"})
            titles.add(title)
            known.add(item.fingerprint)
    accumulated.sort(key=lambda item: item["published_at"], reverse=True)
    return {"items": accumulated, "status": status, "discovery": diagnostics}


def generate_briefing(slot, *, now, since, started, config, assets, indices, existing=None, collected=None):
    if collected is None:
        collected = collect_briefing_inputs(assets, now=now, since=since, started=started)
    result = build_daily_briefing(
        slot=slot, now=now, since=since, items=[NewsItem(**item) for item in collected["items"]],
        source_status=collected["status"], assets=assets, indices=indices, config=config,
        deadline=started + BUDGET_SECONDS, existing=existing,
    )
    result["discovery"] = collected.get("discovery", {})
    return result


def latest_briefing():
    return repo.get_latest_daily_briefing()


def summary_lead(briefing, sentences=2):
    text = (((briefing or {}).get("market") or {}).get("summary") or "").strip()
    return " ".join(re.split(r"(?<=[.!?])\s+", text)[:sentences]) if text else ""


def _human(value):
    try:
        dt = datetime.fromisoformat(value).astimezone(IST)
        return f"{dt.day} {dt:%b %Y %H:%M}"
    except (TypeError, ValueError):
        return ""


def _item(briefing, item_id):
    item = (briefing.get("items") or {}).get(item_id)
    return {**item, "published_human": _human(item.get("published_at"))} if item else None


def asset_news(asset_id, briefing=None):
    briefing = briefing or latest_briefing()
    if not briefing:
        return None
    assessment = (briefing.get("assets") or {}).get(asset_id)
    carried = False
    if not assessment and briefing.get("status") == "partial":
        for row in repo.list_daily_briefings():
            if row["briefing_id"] == briefing.get("briefing_id") or row["created_at"] >= briefing["created_at"]:
                continue
            candidate = repo.get_daily_briefing(row["briefing_id"])
            old = ((candidate or {}).get("assets") or {}).get(asset_id)
            if old and old.get("evidence_format") == "attributed_headlines_v1":
                briefing, assessment, carried = candidate, old, True
                break
    if not assessment:
        if briefing.get("status") != "partial":
            return None
        assessment = {"impact": "unclear", "label": "Coverage incomplete",
                      "summary": "A verified update is unavailable for this story."}
    return {**assessment, "items": [x for i in assessment.get("item_ids", []) if (x := _item(briefing, i))],
            "slot_label": briefing_label(briefing), "generated_human": _human(briefing.get("generated_at")),
            "briefing_id": briefing.get("briefing_id"), "carried": carried,
            "disclaimer": briefing.get("disclaimer", "")}


def briefing_label(briefing):
    from portal.backend.analysis_market import equity_session

    slot = briefing.get("slot")
    label = SLOTS.get(slot, "Briefing")
    if slot == "manual" or not briefing.get("refresh"):
        return label
    try:
        intended = datetime.fromisoformat(briefing["refresh"]["intended_at"]).astimezone(IST)
        published = datetime.fromisoformat(briefing["refresh"]["published_at"]).astimezone(IST)
    except (KeyError, ValueError, TypeError):
        return label
    if not equity_session(intended.date()):
        return "Daily briefing"
    return "Delayed daily briefing" if published - intended > timedelta(minutes=15) else label


def index_impacts(briefing=None):
    return ((briefing or {}).get("market") or {}).get("indices") or {}


def top_market_items(briefing, limit=3):
    if not briefing:
        return []
    return [{**item, "why": row.get("why", "")} for row in ((briefing.get("market") or {}).get("key_items") or [])[:limit]
            if (item := _item(briefing, row.get("item_id")))]
