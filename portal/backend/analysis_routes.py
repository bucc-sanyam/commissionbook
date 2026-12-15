"""Flask routes for the private Analysis & Learning portal."""
from __future__ import annotations

import json
import re
from typing import Optional
from pathlib import Path

from functools import wraps
from flask import Blueprint, abort, jsonify, redirect, render_template, request, session, url_for

from portal.backend import analysis_repository as repo
from portal.backend.research_profiles import RESEARCH_PROFILES
from portal.backend.research_stories import ACTS, STORIES
from portal.backend.analysis_market import build_illustrative_outlook
from stock_analysis.calculations.fundamentals import build_fundamental_story
from stock_analysis.learning import (
    evaluate_calculator,
    evaluate_concept_check,
    get_glossary_entry,
    list_glossary_entries,
    pick_daily_concept,
)

analysis_bp = Blueprint("analysis", __name__, url_prefix="/analysis")


def _current_principal() -> tuple[Optional[str], Optional[str]]:
    if session.get("admin"):
        return ("admin", str(session.get("admin_user", "admin")))
    if session.get("client_id"):
        return ("client", str(session.get("client_id")))
    return (None, None)


def sparkline_points(snapshot: Optional[dict], width: int = 120, height: int = 36, samples: int = 60) -> str:
    closes = (snapshot or {}).get("series", {}).get("close") or []
    if len(closes) < 2:
        return ""
    step = max(1, len(closes) // samples)
    values = closes[::step] + ([closes[-1]] if (len(closes) - 1) % step else [])
    low, high = min(values), max(values)
    span = (high - low) or 1
    return " ".join(
        f"{i / (len(values) - 1) * width:.1f},{height - 2 - (v - low) / span * (height - 4):.1f}" for i, v in enumerate(values)
    )


def client_access_enabled() -> bool:
    from portal.backend.web import setting
    return setting("analysis_client_access", "off") == "on"


def admin_or_client_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        ptype, pid = _current_principal()
        if not ptype or not pid:
            if request.path.startswith("/analysis/api/"):
                abort(401, description="Authentication required.")
            return redirect(url_for("login", next=request.path))
        if ptype != "admin" and not client_access_enabled():
            abort(403, description="Research stories are not available to clients yet.")
        return function(*args, **kwargs)
    return wrapper


def admin_only_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        ptype, _ = _current_principal()
        if ptype != "admin":
            abort(403, description="Administrator access required.")
        return function(*args, **kwargs)
    return wrapper


@analysis_bp.route("", methods=["GET"])
@analysis_bp.route("/", methods=["GET"])
@admin_or_client_required
def analysis_index():
    from portal.backend.analysis_market import load_index_pulse
    from portal.backend.daily_briefing import SLOTS, _human, index_impacts, latest_briefing, summary_lead, top_market_items
    from portal.backend.story_view_model import _build_market_from_v2
    from portal.backend.briefing_archive import library_highlights, publication_time
    from portal.backend.daily_briefing import IST
    from stock_analysis.news.editorial import same_event
    from datetime import datetime

    ptype, pid = _current_principal()
    is_admin = ptype == "admin"
    items = repo.list_assets(include_drafts=is_admin)
    requests_list = repo.list_research_requests(client_id=None if is_admin else pid)
    progress = repo.get_learning_progress(ptype, pid)
    snapshots = {item["asset"]["asset_id"]: repo.get_market_snapshot(item["asset"]["asset_id"]) for item in items}
    for item in items:
        aid = item["asset"]["asset_id"]
        if snapshots.get(aid) is None and item["asset"].get("is_imported"):
            imp = repo.get_imported_story(aid, include_drafts=is_admin)
            st = (imp or {}).get("story") or {}
            if st.get("format") == "v2":
                mkt = _build_market_from_v2((st.get("datasets") or {}).get("market"))
                if mkt:
                    snapshots[aid] = mkt
    briefing = latest_briefing()
    briefing_at = publication_time(briefing) if briefing else None
    briefing_highlights = library_highlights(briefing, per_section=2) if briefing else []
    highlight_titles = [item["title"] for item in briefing_highlights]
    market_news = [
        item for item in top_market_items(briefing, 5)
        if not any(same_event(item["title"], title) for title in highlight_titles)
    ][:3]
    briefing_summary = summary_lead(briefing, 1)
    if briefing_summary and any(same_event(briefing_summary, item["title"]) or same_event(briefing_summary, item["summary"])
                                for item in briefing_highlights if item.get("summary")):
        briefing_summary = ""
    return render_template(
        "analysis/index.html",
        stories=STORIES,
        snapshots=snapshots,
        index_pulse=load_index_pulse(),
        briefing=briefing,
        briefing_is_today=bool(briefing_at and briefing_at.date() == datetime.now(IST).date()),
        briefing_summary=briefing_summary,
        briefing_slots=SLOTS,
        human_time=_human,
        index_news=index_impacts(briefing),
        briefing_highlights=briefing_highlights,
        market_news=market_news,
        sparklines={asset_id: sparkline_points((snap or {}).get("hero_series") or snap, samples=240) for asset_id, snap in snapshots.items()},
        items=items,
        requests_list=requests_list,
        is_admin=is_admin,
        saved_count=sum(1 for p in progress.values() if p.saved_at),
        research_profiles=RESEARCH_PROFILES,
        pending_updates_count=repo.count_pending_updates() if is_admin else 0,
        admin_signals_count=len((repo.get_admin_signals().get("latest") or {})) if is_admin else 0,
        active_nav="analysis",
    )


@analysis_bp.route("/briefing", methods=["GET"])
@admin_or_client_required
def analysis_briefing():
    from datetime import date, datetime, timedelta
    from portal.backend.briefing_archive import archive_page, briefing_events, briefing_view, publication_time
    from portal.backend.daily_briefing import IST, _human, briefing_label, top_market_items
    from stock_analysis.news.sections import SECTIONS

    ptype, _ = _current_principal()
    today = datetime.now(IST).date()
    before = None
    if request.args.get("before"):
        try:
            before = date.fromisoformat(request.args["before"])
            if before > today:
                abort(400)
        except ValueError:
            abort(400, description="Use an ISO date for the archive page.")
    assets = {item["asset"]["asset_id"]: item["asset"] for item in repo.list_assets(include_drafts=False)}
    req_id = request.args.get("id")
    selected = repo.get_daily_briefing(req_id) if req_id else None
    if req_id and selected is None:
        abort(404, description="Briefing not found.")
    events = briefing_events(selected) if selected else {}
    days, next_before = archive_page(today=today, before=before) if not selected else ([], None)
    return render_template(
        "analysis/briefing.html", days=days, today=today, yesterday=today - timedelta(days=1),
        next_before=next_before, before=before, assets=assets, is_admin=ptype == "admin",
        selected=briefing_view(selected, events) if selected else None, selected_label=briefing_label(selected) if selected else "",
        selected_time=publication_time(selected) if selected else None, human_time=_human,
        selected_events=events, selected_items=top_market_items(selected, 10),
        active_nav="analysis",
        categories=SECTIONS,
    )


@analysis_bp.route("/<asset_id>", methods=["GET"])
@admin_or_client_required
def analysis_detail(asset_id: str):
    from portal.backend.research_chat import chat_ui

    ptype, pid = _current_principal()
    is_admin = ptype == "admin"
    todays_news = None
    imported = repo.get_imported_story(asset_id, include_drafts=is_admin)
    if imported:
        from portal.backend.analysis_market import market_config_for
        from portal.backend.story_view_model import build_imported_story_view_model

        terms = {e.term_id: e.to_dict() for e in list_glossary_entries()}
        config = market_config_for(asset_id, imported["story"])
        feed = repo.get_market_snapshot(asset_id) if config else None
        if feed and config and feed.get("symbol") != config["symbol"]:
            feed = None
        vm = build_imported_story_view_model(
            imported["story"],
            imported["asset_id"],
            feed_snapshot=feed,
            market_config=config,
            known_terms=terms,
            todays_news=todays_news,
        )
        from portal.backend.admin_signals import evaluate_single_admin_signal
        admin_sig = evaluate_single_admin_signal(asset_id) if is_admin else None
        return render_template(
            "analysis/story.html",
            bundle=vm["bundle"],
            research=vm["research"],
            story=vm["story"],
            acts=ACTS,
            fundamentals=vm["fundamentals"],
            peer_valuation=vm["peer_valuation"],
            shareholding=vm["shareholding"],
            divergence=vm["divergence"],
            market=vm["market"],
            outlook=vm["outlook"],
            diagnostics=vm["diagnostics"],
            todays_news=vm["todays_news"],
            can_refresh_market=bool(config),
            preview_form=None,
            terms=terms,
            is_admin=is_admin,
            imported_asset_id=imported["asset_id"],
            pending_updates_count=repo.count_pending_updates() if is_admin else 0,
            admin_signal=admin_sig,
            asset_options=[item["asset"] for item in repo.list_assets(include_drafts=is_admin)],
            daily_concept=None,
            research_chat=chat_ui(imported["asset_id"]),
            active_nav="analysis",
        )
    bundle = repo.get_asset_bundle(asset_id, include_drafts=is_admin)
    if not bundle:
        abort(404, description="Analysis report not found or not published.")
    progress = repo.get_learning_progress(ptype, pid)
    daily_concept = pick_daily_concept(bundle["asset"]["asset_type"], progress)
    glossary_terms = [e.to_dict() for e in list_glossary_entries(bundle["asset"]["asset_type"])]
    story = STORIES.get(asset_id)
    if story:
        rows = story.get("fundamentals", {}).get("rows")
        fundamentals = build_fundamental_story(rows, subject=bundle["asset"]["name"]) if rows else None
        market = repo.get_market_snapshot(asset_id)
        from stock_analysis.calculations.fundamentals import (
            build_fundamental_price_divergence,
            build_peer_valuation_summary,
            build_shareholding_story,
        )
        vp = story.get("valuation_peers")
        peer_valuation = build_peer_valuation_summary(vp["company"], vp["peers"], sector=vp["sector"]) if vp else None
        sh = story.get("shareholding")
        shareholding = build_shareholding_story(sh["quarters"], subject=bundle["asset"]["name"]) if sh else None
        gvp = story.get("growth_vs_price")
        if gvp:
            gvp_rows = [dict(r) for r in gvp["rows"]]
            ret_1y = (market or {}).get("returns", {}).get("1y")
            for r in gvp_rows:
                if r.get("horizon") == "1Y" and r.get("price_change_pct") is None and ret_1y is not None:
                    r["price_change_pct"] = float(ret_1y)
            divergence = build_fundamental_price_divergence(gvp_rows, subject=bundle["asset"]["name"])
        else:
            divergence = None
        terms = {e.term_id: e.to_dict() for e in list_glossary_entries()}
        from portal.backend.admin_signals import evaluate_single_admin_signal
        admin_sig = evaluate_single_admin_signal(asset_id) if is_admin else None
        return render_template(
            "analysis/story.html", bundle=bundle, research=RESEARCH_PROFILES.get(asset_id), story=story, acts=ACTS,
            fundamentals=fundamentals, peer_valuation=peer_valuation, shareholding=shareholding, divergence=divergence,
            market=market, outlook=build_illustrative_outlook(market),
            todays_news=todays_news, can_refresh_market=True, diagnostics=[], preview_form=None,
            terms=terms, is_admin=is_admin,
            pending_updates_count=repo.count_pending_updates() if is_admin else 0,
            admin_signal=admin_sig,
            asset_options=[item["asset"] for item in repo.list_assets(include_drafts=is_admin)],
            daily_concept=daily_concept.to_dict() if daily_concept else None, active_nav="analysis",
            research_chat=chat_ui(asset_id),
        )
    return render_template(
        "analysis/detail.html",
        bundle=bundle,
        research=RESEARCH_PROFILES.get(asset_id),
        asset_options=[item["asset"] for item in repo.list_assets(include_drafts=is_admin)],
        is_admin=is_admin,
        daily_concept=daily_concept.to_dict() if daily_concept else None,
        glossary_terms=glossary_terms,
        progress={k: v.to_dict() for k, v in progress.items()},
        active_nav="analysis",
    )


@analysis_bp.post("/api/stories/<asset_id>/chat")
@admin_or_client_required
def api_research_chat(asset_id):
    import os
    import time
    from flask import current_app
    from portal.backend.database import get_db
    from portal.backend.research_chat import current_research, enabled, read_context, sign_context
    from portal.backend.security import credential_version
    from portal.backend.web import reserve_attempt
    from stock_analysis.chat import answer
    from stock_analysis.news import BriefingConfig
    from stock_analysis.news.gemini_client import generate_json
    from stock_analysis.observability import record_stage_trace

    ptype, principal = _current_principal()
    is_admin = ptype == "admin"
    if not enabled(is_admin=is_admin):
        abort(404)
    if (request.content_length or 0) > 8192:
        abort(413)
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or set(data) - {"question", "context", "topic"}:
        abort(400, description="Send only a question and the story context.")
    question, context, topic_token = data.get("question"), data.get("context"), data.get("topic")
    if not isinstance(question, str) or not question.strip() or len(question) > 500:
        abort(400, description="Enter a question of up to 500 characters.")
    if not isinstance(context, str) or len(context) > 2048 or (
        topic_token is not None and (not isinstance(topic_token, str) or len(topic_token) > 2048)
    ):
        abort(400, description="Reload the story to renew the chat session.")
    reserve_attempt(f"research-chat:{ptype}:{principal}", 10, "Wait up to five minutes before asking again.")
    research = current_research(asset_id, is_admin=is_admin)
    if not research:
        abort(404)
    valid, context_topic = read_context(context, research, is_admin=is_admin)
    if not valid or context_topic:
        abort(409, description="This story or session has changed. Reload to continue.")
    topic = None
    if topic_token:
        valid, topic = read_context(topic_token, research, is_admin=is_admin)
        if not valid or not topic:
            abort(409, description="Clear this conversation or reload the story.")

    config = BriefingConfig.from_env()
    chat_model = os.environ.get("RESEARCH_CHAT_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"

    def choose(**kwargs):
        from stock_analysis.news import GeminiError
        from werkzeug.exceptions import TooManyRequests
        try:
            reserve_attempt("research-chat:provider", 60, "The chat is busy. Try again shortly.")
        except TooManyRequests:
            raise GeminiError("local_budget") from None
        max_tokens = kwargs.pop("max_output_tokens", 700)
        return generate_json(api_key=config.api_key, model=chat_model, timeout=12, max_output_tokens=max_tokens, **kwargs)

    started = time.monotonic()
    result = answer(research, question, topic=topic, choose=choose if config.enabled else None, is_admin=is_admin)
    db = get_db()
    sid = credential_version(current_app.secret_key, session.get("sid", ""))
    alive = db.execute("SELECT 1 FROM auth_sessions WHERE token_hash = ? AND expires_at > ?",
                       (sid, int(time.time()))).fetchone()
    if not alive:
        abort(401)
    if is_admin:
        if not session.get("admin"):
            abort(403)
    else:
        access = db.execute("SELECT value FROM settings WHERE key = 'analysis_client_access'").fetchone()
        if not access or access["value"] != "on":
            abort(403)
    latest = current_research(asset_id, is_admin=is_admin)
    if not latest or latest.revision != research.revision:
        abort(409, description="This research has changed. Reload the story to continue.")

    story_path = url_for("analysis.analysis_detail", asset_id=research.asset_id)
    from dataclasses import asdict

    sections = [{"label": section.label, "text": section.text, "note": section.note, "details": section.details,
                 "table": asdict(section.table) if section.table else None, "citations": [
        {"label": anchor.replace("-", " ").replace("_", " ").capitalize(), "href": story_path + "#" + anchor}
        for anchor in dict.fromkeys(section.anchors) if re.fullmatch(r"[a-z][a-z0-9_-]{0,60}", anchor)
    ] + [{"label": label, "href": href} for label, href in section.links]} for section in result.sections]
    record_stage_trace({"stage": "research_chat", "asset_id": asset_id,
                        "duration_ms": round((time.monotonic() - started) * 1000), "validation_ok": True})
    response = jsonify(kind=result.kind, sections=sections, as_of=research.as_of,
                       topic=sign_context(research, result.topic, is_admin=is_admin) if result.topic else None)
    response.headers["Cache-Control"] = "private, no-store"
    return response


@analysis_bp.route("/glossary", methods=["GET"])
@admin_or_client_required
def analysis_glossary():
    ptype, pid = _current_principal()
    progress = repo.get_learning_progress(ptype, pid)
    entries = [e.to_dict() for e in list_glossary_entries()]
    return render_template(
        "analysis/glossary.html",
        entries=entries,
        progress={k: v.to_dict() for k, v in progress.items()},
        is_admin=(ptype == "admin"),
        active_nav="analysis",
    )


@analysis_bp.route("/requests", methods=["POST"])
@admin_or_client_required
def submit_research_request():
    ptype, pid = _current_principal()
    asset_text = (request.form.get("asset_text") or "").strip()
    note = (request.form.get("note") or "").strip()
    if not asset_text:
        abort(400, description="Asset name or symbol is required.")
    repo.create_research_request(client_id=pid, asset_text=asset_text, note=note)
    return redirect(url_for("analysis.analysis_index"))


@analysis_bp.route("/admin/requests/<request_id>/decision", methods=["POST"])
@admin_only_required
def decide_research_request(request_id: str):
    status = (request.form.get("status") or "").strip()
    decision = (request.form.get("admin_decision") or "").strip()
    updated = repo.decide_research_request(request_id, status=status, admin_decision=decision)
    if not updated:
        abort(404, description="Research request not found.")
    return redirect(url_for("analysis.analysis_index"))


@analysis_bp.route("/admin/reports/<report_id>/publish", methods=["POST"])
@admin_only_required
def publish_report(report_id: str):
    pub_state = (request.form.get("publication_state") or "published").strip()
    repo.set_report_publication(report_id, pub_state)
    next_url = request.form.get("next") or url_for("analysis.analysis_index")
    return redirect(next_url)


@analysis_bp.route("/api/glossary/<term_id>", methods=["GET"])
@admin_or_client_required
def api_get_glossary(term_id: str):
    ptype, pid = _current_principal()
    entry = get_glossary_entry(term_id)
    if not entry:
        return jsonify({"error": "Glossary term not found"}), 404
    prog = repo.upsert_learning_progress(ptype, pid, term_id, viewed=True)
    return jsonify({"entry": entry.to_dict(), "progress": prog})


@analysis_bp.route("/api/learning/progress", methods=["POST"])
@admin_or_client_required
def api_save_learning_progress():
    ptype, pid = _current_principal()
    data = request.get_json(silent=True) or {}
    term_id = str(data.get("term_id") or "").strip()
    if not get_glossary_entry(term_id):
        return jsonify({"error": "Unknown term_id"}), 400
    saved = data.get("saved")
    prog = repo.upsert_learning_progress(
        ptype,
        pid,
        term_id,
        viewed=bool(data.get("viewed", True)),
        saved=saved if isinstance(saved, bool) else None,
    )
    return jsonify({"progress": prog})


@analysis_bp.route("/api/learning/check", methods=["POST"])
@admin_or_client_required
def api_check_concept():
    ptype, pid = _current_principal()
    data = request.get_json(silent=True) or {}
    term_id = str(data.get("term_id") or "").strip()
    if not get_glossary_entry(term_id):
        return jsonify({"error": "Unknown term_id"}), 400
    selected_index = int(data.get("selected_index", -1))
    prior = repo.get_learning_progress(ptype, pid).get(term_id)
    prior_stage = prior.review_stage if prior else 0
    result = evaluate_concept_check(term_id, selected_index, prior_stage=prior_stage)
    prog = repo.upsert_learning_progress(
        ptype,
        pid,
        term_id,
        viewed=True,
        attempted=True,
        answered_correctly=result["correct"],
        next_review_at=result["next_review_at"],
        review_stage=result["review_stage"],
    )
    return jsonify({"result": result, "progress": prog})


@analysis_bp.route("/api/learning/calculate", methods=["POST"])
@admin_or_client_required
def api_calculate_term():
    data = request.get_json(silent=True) or {}
    kind = str(data.get("kind") or "").strip()
    inputs = data.get("inputs") or {}
    return jsonify(evaluate_calculator(kind, inputs))


@analysis_bp.route("/api/daily-update", methods=["POST"])
def api_daily_update():
    """Refresh public discovery links, market snapshots, and/or index levels."""
    import time as _time
    import httpx
    from portal.backend.analysis_market import (
        refresh_all_market_snapshots,
        refresh_index_snapshots,
        stage_all_market_snapshots,
        stage_index_snapshots,
    )
    from portal.backend.security import has_cron_credential
    from stock_analysis.providers.public_data import NEWS_QUERIES, discover_news

    is_cron = has_cron_credential()
    if not session.get("admin") and not is_cron:
        abort(401, description="Unauthorized daily update invocation.")
    hitl_stage = bool(session.get("admin") and not is_cron)

    raw_part = request.args.get("part")
    part = (raw_part or "").strip().lower()
    if raw_part is not None and part not in {"links", "market", "indices", "all"}:
        return jsonify(error=f"Unknown part {raw_part!r}."), 400
    run_id = request.args.get("run_id")
    if run_id and part:
        if not repo.refresh_ledger_available():
            return jsonify(error="refresh_migration_required"), 503
        from portal.backend.research_refresh import resume
        body, status = resume(run_id, "cron" if is_cron else "admin", part)
        return jsonify(body), status

    deadline = _time.monotonic() + 50.0
    run_links = part in {"", "links", "all"}
    run_market = part in {"", "market", "all"}
    run_indices = part in {"indices", "all"}

    updates: dict = {}
    link_failed: list[str] = []
    if run_links:
        for item in repo.list_assets():
            asset_id = item["asset"]["asset_id"]
            if asset_id not in NEWS_QUERIES:
                continue
            try:
                updates[asset_id] = discover_news(asset_id)
            except (httpx.HTTPError, ValueError):
                link_failed.append(asset_id)
        repo.save_public_news(updates)

    market = {"refreshed": [], "failed": [], "skipped": [], "remaining": []}
    if run_market:
        ids = [item["asset"]["asset_id"] for item in repo.list_assets()]
        market = (stage_all_market_snapshots if hitl_stage else refresh_all_market_snapshots)(ids, deadline=deadline)

    idx_res = {"refreshed": [], "failed": []}
    if run_indices:
        idx_res = stage_index_snapshots() if hitl_stage else refresh_index_snapshots()

    if raw_part is None:
        any_ok = bool(updates or market["refreshed"])
        any_fail = bool(link_failed or market["failed"])
        status = 503 if any_fail and not any_ok else 200
        return jsonify(
            completed=len(updates),
            failed=link_failed,
            market_refreshed=market["refreshed"],
            market_failed=market["failed"],
            market_skipped=market["skipped"],
            market_remaining=market["remaining"],
        ), status

    all_failed = link_failed + market["failed"] + idx_res["failed"]
    any_ok = bool(updates or market["refreshed"] or idx_res["refreshed"])
    status = 503 if all_failed and not any_ok else 200
    body: dict = {"part": part, "failed": all_failed}
    if run_links:
        body["completed"] = len(updates)
    if run_market:
        body.update({
            "market_refreshed": market["refreshed"],
            "market_failed": market["failed"],
            "market_skipped": market["skipped"],
            "market_remaining": market["remaining"],
        })
    if run_indices:
        body.update({
            "indices_refreshed": idx_res["refreshed"],
            "indices_failed": idx_res["failed"],
        })
    return jsonify(body), status


@analysis_bp.route("/api/daily-briefing", methods=["POST"])
def api_daily_briefing():
    from portal.backend.daily_briefing import SLOTS, run_daily_briefing
    from portal.backend.security import has_cron_credential

    is_cron = has_cron_credential()
    if not session.get("admin") and not is_cron:
        abort(401, description="Unauthorized daily briefing invocation.")
    slot = (request.args.get("slot") or "manual").strip().lower()
    if slot not in SLOTS:
        return jsonify(error=f"Unknown slot {slot!r}."), 400
    run_id = request.args.get("run_id")
    if run_id:
        if not repo.refresh_ledger_available():
            return jsonify(error="refresh_migration_required"), 503
        from portal.backend.research_refresh import resume as resume_run
        body, status = resume_run(run_id, "cron" if is_cron else "admin", "briefing", slot=slot)
        return jsonify(body), status
    resume = (request.args.get("resume") or "0").strip().lower() in {"1", "true", "yes"}
    body, status = run_daily_briefing(slot, resume=resume, stage=bool(session.get("admin") and not is_cron))
    return jsonify(body), status


@analysis_bp.post("/api/refresh-run")
def api_refresh_run():
    from portal.backend.daily_briefing import SLOTS
    from portal.backend.research_refresh import start
    from portal.backend.security import has_cron_credential

    is_cron = has_cron_credential()
    if not is_cron and not session.get("admin"):
        abort(401)
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("slot"), str) or data["slot"] not in SLOTS:
        return jsonify(error="invalid_slot"), 400
    if not is_cron and data["slot"] != "manual":
        return jsonify(error="invalid_slot"), 400
    if not repo.refresh_ledger_available():
        return jsonify(error="refresh_migration_required"), 503
    key, intended = data.get("request_key"), data.get("intended_at")
    if any(value is not None and (not isinstance(value, str) or len(value) > 100) for value in (key, intended)):
        return jsonify(error="invalid_run_input"), 400
    body, status = start(data["slot"], "cron" if is_cron else "admin", key=key, intended_at=intended if is_cron else None)
    return jsonify(body), status


@analysis_bp.get("/api/refresh-health")
def api_refresh_health():
    from portal.backend.research_refresh import scheduled_health
    from portal.backend.security import has_cron_credential

    if not session.get("admin") and not has_cron_credential():
        abort(401)
    if not repo.refresh_ledger_available():
        return jsonify(error="refresh_migration_required"), 503
    slots = scheduled_health()
    return jsonify(slots=slots), 503 if any(row["status"] not in {"on_time", "due", "working"} for row in slots) else 200


def _refresh_admin_signals_quietly(asset_ids: Optional[list[str]] = None) -> int:
    """Refresh admin-only Gemini buy/sell calls when market refresh runs without blocking redirects."""
    import time as _time
    from portal.backend.admin_signals import run_admin_signals
    from stock_analysis.news.config import BriefingConfig

    cfg = BriefingConfig.from_env()
    if not cfg.enabled:
        return 0
    try:
        res, status = run_admin_signals(
            asset_ids=asset_ids,
            deadline=_time.monotonic() + 20.0,
            config=cfg,
        )
        return int(res.get("generated", 0)) if status == 200 else 0
    except Exception:
        return 0


@analysis_bp.route("/admin/assets/<asset_id>/refresh-market", methods=["POST"])
@admin_only_required
def refresh_market(asset_id: str):
    import httpx
    from flask import flash
    from portal.backend.analysis_market import (
        market_config_for,
        stage_all_market_snapshots,
        stage_index_snapshots,
        stage_market_snapshot,
    )
    if asset_id == "all":
        import time as _time
        ids = [item["asset"]["asset_id"] for item in repo.list_assets()]
        mkt_res = stage_all_market_snapshots(ids, deadline=_time.monotonic() + 45.0)
        idx_res = stage_index_snapshots()
        staged = mkt_res["refreshed"] + idx_res["refreshed"]
        failed = mkt_res["failed"] + idx_res["failed"]
        if staged:
            _refresh_admin_signals_quietly(None)
            flash(f"Staged market changes for {len(staged)} symbol(s). Review and approve before stories update.", "info")
        if failed:
            flash(f"Could not fetch: {', '.join(failed)}", "error")
        return redirect(url_for("analysis.review_pending_updates") if staged else url_for("analysis.analysis_index"))
    imported = repo.get_imported_story(asset_id, include_drafts=True)
    if asset_id not in STORIES and not imported:
        abort(404)
    story = (imported or {}).get("story")
    try:
        if not market_config_for(asset_id, story):
            _refresh_admin_signals_quietly([asset_id])
            flash("This story has no price feed. Edit it and add tracking.price_feed to show daily charts.", "info")
            return redirect(url_for("analysis.analysis_detail", asset_id=asset_id))
        stage_market_snapshot(asset_id, story=story)
        _refresh_admin_signals_quietly([asset_id])
        flash("Market update staged for review. Live research story is unchanged until approved.", "info")
        return redirect(url_for("analysis.review_pending_updates"))
    except (httpx.HTTPError, ValueError) as exc:
        flash(f"Market data could not be refreshed: {exc}", "error")
        return redirect(url_for("analysis.analysis_detail", asset_id=asset_id))


@analysis_bp.route("/admin/signals", methods=["GET"])
@admin_only_required
def admin_signals_view():
    from portal.backend.admin_signals import build_signals_dashboard
    from portal.backend.daily_briefing import _human

    dashboard = build_signals_dashboard()
    return render_template(
        "analysis/admin_signals.html",
        dashboard=dashboard,
        human_time=_human,
        pending_updates_count=repo.count_pending_updates(),
        admin_signals_count=dashboard["scorecard"]["total_calls"],
        is_admin=True,
        active_nav="analysis",
    )


@analysis_bp.route("/admin/signals/refresh", methods=["POST"])
@admin_only_required
def refresh_admin_signals_route():
    from flask import flash
    from portal.backend.admin_signals import run_admin_signals

    wants_json = "application/json" in (request.headers.get("Accept") or "") or request.is_json
    asset_id = (request.form.get("asset_id") or "").strip() or None
    body, status = run_admin_signals(asset_ids=[asset_id] if asset_id else None)
    if wants_json:
        return jsonify(body), status
    if body.get("status") == "partial":
        flash(f"Updated {body['generated']} call(s). Kept existing calls for {len(body['remaining'])} stories where Gemini could not return a new result.", "warning")
    elif status == 200:
        flash(f"Generated {body.get('generated', 0)} admin Gemini call(s).", "success")
    elif body.get("error") in {"server", "timeout", "rate_limited", "network_error", "deadline", "incomplete"}:
        flash("Gemini did not return fresh calls after retrying. Existing calls are still saved. Try again shortly or refresh a single story.", "error")
    else:
        flash(f"Admin Gemini calls could not be updated ({body.get('error', 'error')}).", "error")
    return redirect(url_for("analysis.admin_signals_view"))


@analysis_bp.route("/admin/signals/<signal_id>/outcome", methods=["POST"])
@admin_only_required
def mark_admin_signal_outcome_route(signal_id: str):
    from flask import flash

    outcome = (request.form.get("outcome") or "").strip().lower() or None
    if repo.set_admin_signal_outcome(signal_id, outcome):
        flash("Prediction outcome updated.", "success")
    else:
        flash("Signal record not found.", "error")
    return redirect(url_for("analysis.admin_signals_view"))


@analysis_bp.route("/admin/review", methods=["GET"])
@admin_only_required
def review_pending_updates():
    from portal.backend.briefing_archive import briefing_events, briefing_view
    from portal.backend.daily_briefing import SLOTS, _briefing_diff_and_sources, _human, top_market_items
    from portal.backend.research_refresh import pending_runs
    from stock_analysis.news.sections import SECTIONS

    def preview(briefing):
        if not briefing:
            return None
        events = briefing_events(briefing)
        return {"briefing": briefing_view(briefing, events), "events": events,
                "items": top_market_items(briefing, 10)}

    pending = repo.list_pending_updates()
    runs = pending_runs() if repo.refresh_ledger_available() else []
    published_assets = {item["asset"]["asset_id"]: item["asset"] for item in repo.list_assets(include_drafts=False)}
    legacy = pending["briefing"]
    legacy_preview = None
    if legacy:
        briefing = repo.get_daily_briefing(legacy["briefing_id"], include_unpublished=True)
        if briefing and briefing["status"] == "staged":
            legacy_preview = preview({**briefing, "status": legacy["final_status"]})
            # Re-render legacy cached comparisons with the same cleaned text as the preview.
            legacy["diff"], legacy["sources"] = _briefing_diff_and_sources(repo.get_latest_daily_briefing(), briefing)
    return render_template(
        "analysis/review.html",
        pending=pending,
        refresh_runs=[{**run, "preview": preview(run["briefing"])} for run in runs],
        legacy_preview=legacy_preview,
        assets=published_assets,
        pending_count=len(pending["market"]) + (1 if pending["briefing"] else 0),
        slots=SLOTS,
        categories=SECTIONS,
        human_time=_human,
        is_admin=True,
        active_nav="analysis",
    )


@analysis_bp.post("/admin/review/run/<run_id>/<decision>")
@admin_only_required
def review_refresh_run(run_id, decision):
    from flask import flash
    from portal.backend.research_refresh import review

    if decision not in {"approve", "discard"}:
        abort(404)
    if not repo.refresh_ledger_available():
        abort(404)
    body, status = review(run_id, approve=decision == "approve")
    if request.is_json:
        return jsonify(body), status
    if status == 200:
        flash("Refresh published." if decision == "approve" else "Refresh discarded.", "success")
    else:
        flash("This refresh is no longer current. Discard it and start a new refresh.", "error")
    return redirect(url_for("analysis.review_pending_updates"))


@analysis_bp.route("/admin/review/<kind>/<target_id>/approve", methods=["POST"])
@admin_only_required
def approve_pending_update_route(kind: str, target_id: str):
    from flask import flash
    if repo.approve_pending_update(kind, target_id):
        flash("Approved and applied to live research.", "success")
    else:
        flash("Pending update was not found.", "error")
    return redirect(url_for("analysis.review_pending_updates"))


@analysis_bp.route("/admin/review/<kind>/<target_id>/discard", methods=["POST"])
@admin_only_required
def discard_pending_update_route(kind: str, target_id: str):
    from flask import flash
    if repo.discard_pending_update(kind, target_id):
        flash("Discarded staged update. Live research is unchanged.", "info")
    else:
        flash("Pending update was not found.", "error")
    return redirect(url_for("analysis.review_pending_updates"))


@analysis_bp.route("/admin/review/approve-all", methods=["POST"])
@admin_only_required
def approve_all_pending_updates_route():
    from flask import flash
    count = repo.approve_all_pending_updates()
    flash(f"Approved {count} staged update(s) and updated live research.", "success")
    return redirect(url_for("analysis.analysis_index"))


@analysis_bp.route("/admin/review/discard-all", methods=["POST"])
@admin_only_required
def discard_all_pending_updates_route():
    from flask import flash
    count = repo.discard_all_pending_updates()
    flash(f"Discarded {count} staged update(s). Live research is unchanged.", "info")
    return redirect(url_for("analysis.analysis_index"))


_MAX_IMPORT_BYTES = 5 * 1024 * 1024


def _parse_import_submission(stock_name: str, raw_markdown: str, json_file) -> tuple[dict, str]:
    """Decode optional .json upload or textarea and dispatch to v2 JSON or v1/legacy Markdown."""
    from portal.backend.story_importer import StoryImportError, parse_stock_story_markdown
    from portal.backend.story_v2 import looks_like_json_candidate, normalize_v2_story, parse_and_validate_v2

    has_file = bool(json_file and getattr(json_file, "filename", ""))
    text_val = raw_markdown or ""
    if has_file:
        raw_bytes = json_file.read(_MAX_IMPORT_BYTES + 1)
        if len(raw_bytes) > _MAX_IMPORT_BYTES:
            raise StoryImportError("Uploaded .json file exceeds the 5 MB limit.")
        try:
            file_text = raw_bytes.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise StoryImportError("Uploaded file must be valid UTF-8 text.") from exc
        if text_val.strip() and text_val.strip() != file_text.strip():
            raise StoryImportError(
                "Both the textarea and a .json file were provided with different content. Clear the textarea or remove the file."
            )
        text_val = file_text

    if has_file or looks_like_json_candidate(text_val):
        doc = parse_and_validate_v2(stock_name, text_val)
        return normalize_v2_story(doc, stock_name or None), text_val

    return parse_stock_story_markdown(stock_name, text_val), text_val


def _refresh_feed_quietly(asset_id: str, story: dict) -> None:
    import httpx
    from flask import flash
    from portal.backend.analysis_market import market_config_for, refresh_market_snapshot

    config = market_config_for(asset_id, story)
    if not config:
        repo.delete_market_snapshot(asset_id)
        return
    existing = repo.get_market_snapshot(asset_id)
    if existing and existing.get("symbol") != config["symbol"]:
        repo.delete_market_snapshot(asset_id)
    try:
        refresh_market_snapshot(asset_id, story=story)
    except (httpx.HTTPError, ValueError):
        flash("Story saved. Its price chart will appear after the next market refresh.", "info")


def _render_v2_preview(parsed: dict, asset_id: str, stock_name: str, raw_markdown: str, expected_updated_at: Optional[str]):
    import httpx
    from portal.backend.analysis_market import build_feed_snapshot, market_config_for
    from portal.backend.story_view_model import build_imported_story_view_model

    terms = {e.term_id: e.to_dict() for e in list_glossary_entries()}
    config = market_config_for(asset_id, parsed)
    try:
        feed = build_feed_snapshot(config) if config else None
    except (httpx.HTTPError, ValueError):
        feed = None
    vm = build_imported_story_view_model(
        parsed,
        asset_id,
        feed_snapshot=feed,
        market_config=config,
        known_terms=terms,
        todays_news=None,
    )
    return render_template(
        "analysis/story.html",
        bundle=vm["bundle"],
        research=vm["research"],
        story=vm["story"],
        acts=ACTS,
        fundamentals=vm["fundamentals"],
        peer_valuation=vm["peer_valuation"],
        shareholding=vm["shareholding"],
        divergence=vm["divergence"],
        market=vm["market"],
        outlook=vm["outlook"],
        diagnostics=vm["diagnostics"],
        todays_news=vm["todays_news"],
        can_refresh_market=False,
        preview_form={
            "action_url": request.path,
            "stock_name": stock_name,
            "raw_text": raw_markdown,
            "expected_updated_at": expected_updated_at,
        },
        terms=terms,
        is_admin=True,
        imported_asset_id=asset_id,
        asset_options=[item["asset"] for item in repo.list_assets(include_drafts=True)],
        daily_concept=None,
        active_nav="analysis",
    )


@analysis_bp.route("/import", methods=["GET", "POST"])
@admin_only_required
def import_stock_analysis():
    from portal.backend.story_importer import StoryImportError, normalize_stock_name
    from portal.backend.story_view_model import build_imported_story_view_model, build_summary_payload

    stock_name = ""
    raw_markdown = ""
    error_msg = None
    preview_story = None
    preview_vm = None

    if request.method == "POST":
        stock_name = (request.form.get("stock_name") or "").strip()
        raw_markdown = request.form.get("raw_markdown") or ""
        json_file = request.files.get("json_file")
        action = (request.form.get("action") or "publish").strip().lower()

        if action != "edit":
            try:
                parsed, raw_markdown = _parse_import_submission(stock_name, raw_markdown, json_file)
                if action == "preview":
                    if parsed.get("format") == "v2":
                        return _render_v2_preview(parsed, parsed["asset_id"], stock_name or parsed["stock_name"], raw_markdown, None)
                    preview_story = parsed
                    preview_vm = build_imported_story_view_model(parsed, parsed["asset_id"])
                else:
                    summary_payload = build_summary_payload(parsed)
                    saved = repo.save_imported_story(
                        asset_id=parsed["asset_id"],
                        stock_name=parsed["stock_name"],
                        normalized_name=normalize_stock_name(parsed["stock_name"]),
                        listing=parsed["listing"],
                        raw_markdown=raw_markdown,
                        story_payload=parsed,
                        summary_payload=summary_payload,
                        publication_state="published",
                        asset_type=parsed["asset_type"],
                        instrument=parsed["instrument"],
                        currency=parsed["currency"],
                        quote_unit=parsed["quote_unit"],
                        chapter_count=parsed["chapter_count"],
                        identity_key=parsed["identity_key"],
                    )
                    _refresh_feed_quietly(saved["asset_id"], parsed)
                    return redirect(url_for("analysis.analysis_detail", asset_id=saved["asset_id"]))
            except (StoryImportError, ValueError) as exc:
                error_msg = str(exc)

    terms = {e.term_id: e.to_dict() for e in list_glossary_entries()} if preview_vm else {}
    return render_template(
        "analysis/import.html",
        stock_name=stock_name,
        raw_markdown=raw_markdown,
        error_msg=error_msg,
        preview_story=preview_story,
        preview_vm=preview_vm,
        terms=terms,
        acts=ACTS,
        is_admin=True,
        editing_asset_id=None,
        expected_updated_at=None,
        active_nav="analysis",
    )


@analysis_bp.route("/<asset_id>/delete", methods=["POST"])
@admin_only_required
def delete_imported_story(asset_id: str):
    if asset_id in STORIES or not repo.delete_imported_story(asset_id):
        abort(404)
    repo.delete_market_snapshot(asset_id)
    return redirect(url_for("analysis.analysis_index"))


@analysis_bp.route("/<asset_id>/edit", methods=["GET", "POST"])
@admin_only_required
def edit_imported_story(asset_id: str):
    from portal.backend.story_importer import StoryImportError, normalize_stock_name
    from portal.backend.story_view_model import build_imported_story_view_model, build_summary_payload

    existing = repo.get_imported_story(asset_id, include_drafts=True)
    if not existing:
        abort(404, description="Imported story not found.")

    stock_name = existing["stock_name"]
    raw_markdown = existing["raw_markdown"]
    expected_updated_at = existing.get("updated_at")
    error_msg = None
    preview_story = None
    preview_vm = None

    if request.method == "POST":
        stock_name = (request.form.get("stock_name") or "").strip()
        raw_markdown = request.form.get("raw_markdown") or ""
        json_file = request.files.get("json_file")
        expected_updated_at = request.form.get("expected_updated_at") or expected_updated_at
        action = (request.form.get("action") or "publish").strip().lower()
        if action != "edit":
            try:
                parsed, raw_markdown = _parse_import_submission(stock_name, raw_markdown, json_file)
                if action == "preview":
                    if parsed.get("format") == "v2":
                        return _render_v2_preview(parsed, asset_id, stock_name or parsed["stock_name"], raw_markdown, expected_updated_at)
                    preview_story = parsed
                    preview_vm = build_imported_story_view_model(parsed, asset_id)
                else:
                    summary_payload = build_summary_payload(parsed)
                    repo.save_imported_story(
                        asset_id=asset_id,
                        stock_name=parsed["stock_name"],
                        normalized_name=normalize_stock_name(parsed["stock_name"]),
                        listing=parsed["listing"],
                        raw_markdown=raw_markdown,
                        story_payload=parsed,
                        summary_payload=summary_payload,
                        publication_state="published",
                        asset_type=parsed["asset_type"],
                        instrument=parsed["instrument"],
                        currency=parsed["currency"],
                        quote_unit=parsed["quote_unit"],
                        chapter_count=parsed["chapter_count"],
                        identity_key=parsed["identity_key"],
                        explicit_edit=True,
                        expected_updated_at=expected_updated_at,
                    )
                    _refresh_feed_quietly(asset_id, parsed)
                    return redirect(url_for("analysis.analysis_detail", asset_id=asset_id))
            except (StoryImportError, ValueError) as exc:
                error_msg = str(exc)

    terms = {e.term_id: e.to_dict() for e in list_glossary_entries()} if preview_vm else {}
    return render_template(
        "analysis/import.html",
        stock_name=stock_name,
        raw_markdown=raw_markdown,
        error_msg=error_msg,
        preview_story=preview_story,
        preview_vm=preview_vm,
        terms=terms,
        acts=ACTS,
        is_admin=True,
        editing_asset_id=asset_id,
        expected_updated_at=expected_updated_at,
        active_nav="analysis",
    )
