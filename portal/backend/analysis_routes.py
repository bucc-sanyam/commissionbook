"""Flask routes for the private Analysis & Learning portal."""
from __future__ import annotations

from functools import wraps
from flask import Blueprint, abort, jsonify, redirect, render_template, request, session, url_for

from portal.backend import analysis_repository as repo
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


def admin_or_client_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        ptype, pid = _current_principal()
        if not ptype or not pid:
            if request.path.startswith("/analysis/api/"):
                abort(401, description="Authentication required.")
            return redirect(url_for("login", next=request.path))
        if ptype != "admin":
            abort(403, description="Analysis is currently enabled for administrators only.")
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
    ptype, pid = _current_principal()
    is_admin = ptype == "admin"
    items = repo.list_assets(include_drafts=is_admin)
    requests_list = repo.list_research_requests(client_id=None if is_admin else pid)
    progress = repo.get_learning_progress(ptype, pid)
    return render_template(
        "analysis/index.html",
        items=items,
        requests_list=requests_list,
        is_admin=is_admin,
        saved_count=sum(1 for p in progress.values() if p.saved_at),
        active_nav="analysis",
    )


@analysis_bp.route("/<asset_id>", methods=["GET"])
@admin_or_client_required
def analysis_detail(asset_id: str):
    ptype, pid = _current_principal()
    is_admin = ptype == "admin"
    bundle = repo.get_asset_bundle(asset_id, include_drafts=is_admin)
    if not bundle:
        abort(404, description="Analysis report not found or not published.")
    progress = repo.get_learning_progress(ptype, pid)
    daily_concept = pick_daily_concept(bundle["asset"]["asset_type"], progress)
    glossary_terms = [e.to_dict() for e in list_glossary_entries(bundle["asset"]["asset_type"])]
    return render_template(
        "analysis/detail.html",
        bundle=bundle,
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
    return jsonify(completed=len(updates), failed=failed), 503 if failed and not updates else 200
