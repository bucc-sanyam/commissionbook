"""Flask routes for the private Analysis & Learning portal."""
from __future__ import annotations

import json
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

    ptype, pid = _current_principal()
    is_admin = ptype == "admin"
    items = repo.list_assets(include_drafts=is_admin)
    requests_list = repo.list_research_requests(client_id=None if is_admin else pid)
    progress = repo.get_learning_progress(ptype, pid)
    snapshots = {item["asset"]["asset_id"]: repo.get_market_snapshot(item["asset"]["asset_id"]) for item in items}
    return render_template(
        "analysis/index.html",
        stories=STORIES,
        snapshots=snapshots,
        index_pulse=load_index_pulse(),
        sparklines={asset_id: sparkline_points(snap) for asset_id, snap in snapshots.items()},
        items=items,
        requests_list=requests_list,
        is_admin=is_admin,
        saved_count=sum(1 for p in progress.values() if p.saved_at),
        research_profiles=RESEARCH_PROFILES,
        active_nav="analysis",
    )


@analysis_bp.route("/<asset_id>", methods=["GET"])
@admin_or_client_required
def analysis_detail(asset_id: str):
    ptype, pid = _current_principal()
    is_admin = ptype == "admin"
    imported = repo.get_imported_story(asset_id, include_drafts=is_admin)
    if imported:
        from portal.backend.story_view_model import build_imported_story_view_model
        vm = build_imported_story_view_model(imported["story"], imported["asset_id"])
        terms = {e.term_id: e.to_dict() for e in list_glossary_entries()}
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
            terms=terms,
            is_admin=is_admin,
            imported_asset_id=imported["asset_id"],
            asset_options=[item["asset"] for item in repo.list_assets(include_drafts=is_admin)],
            daily_concept=None,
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
        return render_template(
            "analysis/story.html", bundle=bundle, research=RESEARCH_PROFILES.get(asset_id), story=story, acts=ACTS,
            fundamentals=fundamentals, peer_valuation=peer_valuation, shareholding=shareholding, divergence=divergence,
            market=market, outlook=build_illustrative_outlook(market),
            terms=terms, is_admin=is_admin,
            asset_options=[item["asset"] for item in repo.list_assets(include_drafts=is_admin)],
            daily_concept=daily_concept.to_dict() if daily_concept else None, active_nav="analysis",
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
    """Refresh public discovery links for published assets."""
    import httpx
    from portal.backend.security import has_cron_credential
    from stock_analysis.providers.public_data import NEWS_QUERIES, discover_news

    if not session.get("admin") and not has_cron_credential():
        abort(401, description="Unauthorized daily update invocation.")
    from portal.backend.analysis_market import refresh_index_snapshots, refresh_market_snapshot

    part = (request.args.get("part") or "").strip().lower()
    if part == "indices":
        idx_res = refresh_index_snapshots()
        status = 503 if idx_res["failed"] and not idx_res["refreshed"] else 200
        return jsonify(
            part="indices",
            indices_refreshed=idx_res["refreshed"],
            indices_failed=idx_res["failed"],
            failed=idx_res["failed"],
        ), status

    updates = {}
    failed = []
    for item in repo.list_assets():
        asset_id = item["asset"]["asset_id"]
        if asset_id not in NEWS_QUERIES:
            continue
        try:
            updates[asset_id] = discover_news(asset_id)
        except (httpx.HTTPError, ValueError):
            failed.append(asset_id)
    repo.save_public_news(updates)
    refreshed, market_failed = [], []
    for item in repo.list_assets():
        asset_id = item["asset"]["asset_id"]
        if asset_id not in STORIES:
            continue
        try:
            refresh_market_snapshot(asset_id)
            refreshed.append(asset_id)
        except (httpx.HTTPError, ValueError):
            market_failed.append(asset_id)
    status = 503 if (failed or market_failed) and not (updates or refreshed) else 200
    return jsonify(completed=len(updates), failed=failed, market_refreshed=refreshed, market_failed=market_failed), status


@analysis_bp.route("/admin/assets/<asset_id>/refresh-market", methods=["POST"])
@admin_only_required
def refresh_market(asset_id: str):
    import httpx
    from flask import flash
    from portal.backend.analysis_market import refresh_index_snapshots, refresh_market_snapshot
    if asset_id == "all":
        refreshed, failed = [], []
        for aid in list(STORIES.keys()):
            try:
                refresh_market_snapshot(aid)
                refreshed.append(aid)
            except (httpx.HTTPError, ValueError):
                failed.append(aid)
        idx_res = refresh_index_snapshots()
        refreshed.extend(idx_res["refreshed"])
        failed.extend(idx_res["failed"])
        if refreshed:
            flash(f"Market data refreshed for {len(refreshed)} symbol(s).", "success")
        if failed:
            flash(f"Could not refresh: {', '.join(failed)}", "error")
        return redirect(url_for("analysis.analysis_index"))
    imported = repo.get_imported_story(asset_id, include_drafts=True)
    if asset_id not in STORIES and not imported:
        abort(404)
    try:
        if asset_id in STORIES:
            refresh_market_snapshot(asset_id)
            flash("Market data refreshed.", "success")
        else:
            flash("Imported story uses its dated research snapshot.", "info")
    except (httpx.HTTPError, ValueError) as exc:
        flash(f"Market data could not be refreshed: {exc}", "error")
    return redirect(url_for("analysis.analysis_detail", asset_id=asset_id))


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


@analysis_bp.route("/import", methods=["GET", "POST"])
@admin_only_required
def import_stock_analysis():
    from portal.backend.story_importer import StoryImportError, normalize_stock_name
    from portal.backend.story_view_model import build_imported_story_view_model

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

        try:
            parsed, raw_markdown = _parse_import_submission(stock_name, raw_markdown, json_file)
            if action == "preview":
                preview_story = parsed
                preview_vm = build_imported_story_view_model(parsed, parsed["asset_id"])
            else:
                summary_payload = {
                    "hook": parsed["hook"],
                    "research_date": parsed["research_date"],
                    "industry": parsed["industry"],
                    "asset_type": parsed["asset_type"],
                    "currency": parsed["currency"],
                    "quote_unit": parsed["quote_unit"],
                    "chapter_count": parsed["chapter_count"],
                }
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
                return redirect(url_for("analysis.analysis_detail", asset_id=saved["asset_id"]))
        except StoryImportError as exc:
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
    repo.delete_imported_story(asset_id)
    return redirect(url_for("analysis.analysis_index"))


@analysis_bp.route("/<asset_id>/edit", methods=["GET", "POST"])
@admin_only_required
def edit_imported_story(asset_id: str):
    from portal.backend.story_importer import StoryImportError, normalize_stock_name
    from portal.backend.story_view_model import build_imported_story_view_model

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
        try:
            parsed, raw_markdown = _parse_import_submission(stock_name, raw_markdown, json_file)
            if action == "preview":
                preview_story = parsed
                preview_vm = build_imported_story_view_model(parsed, asset_id)
            else:
                summary_payload = {
                    "hook": parsed["hook"],
                    "research_date": parsed["research_date"],
                    "industry": parsed["industry"],
                    "asset_type": parsed["asset_type"],
                    "currency": parsed["currency"],
                    "quote_unit": parsed["quote_unit"],
                    "chapter_count": parsed["chapter_count"],
                }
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
                return redirect(url_for("analysis.analysis_detail", asset_id=asset_id))
        except StoryImportError as exc:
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
