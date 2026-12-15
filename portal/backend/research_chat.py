"""Build a reader-safe view of one published research story."""

from hashlib import sha256
from html.parser import HTMLParser
import json
import math
import re

from flask import current_app, has_request_context, session, url_for
from itsdangerous import BadSignature, URLSafeTimedSerializer

from portal.backend import analysis_repository as repo
from portal.backend.research_profiles import RESEARCH_PROFILES
from portal.backend.research_stories import STORIES
from portal.backend.security import credential_version
from stock_analysis.calculations.fundamentals import build_fundamental_story
from stock_analysis.chat import AdminContext, Evidence, Research, answer
from stock_analysis.chat.policy import normalize, safe_story_text, safe_text
from stock_analysis.learning import get_glossary_entry

CITE = re.compile(r"\[([A-Za-z0-9_-]+)\]")
FINANCIALS = {
    "sales": ("Revenue", "growth"),
    "operating_profit": ("Operating profit", "profit"),
    "net_profit": ("Net profit", "profit"),
    "operating_cash_flow": ("Operating cash flow", "cash"),
}


class ChapterText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "table"}:
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style", "table"} and self.hidden:
            self.hidden -= 1

    def handle_data(self, data):
        if not self.hidden and data.strip():
            self.parts.append(data.strip())


def _number(value):
    return f"{value:,.10g}" if type(value) in (int, float) and math.isfinite(value) else ""


def _money(value, currency):
    quantity = _number(value)
    return f"{'₹' if currency == 'INR' else currency + ' '}{quantity}" if quantity else ""


def _issue_terms(terms, currency):
    low, high = (_money(terms.get(key), currency) for key in ("price_band_low", "price_band_high"))
    price = f"{low}–{high} per share" if low and high else ""
    if not price:
        fixed = _money(terms.get("fixed_offer_price"), currency) or _money(terms.get("final_offer_price"), currency)
        price = f"{fixed} per share" if fixed else ""
    issue = {
        "price_band": ("Recorded offer price", price),
        "lot_size": ("Lot size", f"{_number(terms['lot_size'])} shares" if _number(terms.get("lot_size")) else ""),
    }
    for field, label in (("fresh_issue", "Fresh issue"), ("ofs", "Offer for sale"), ("issue_size", "Total issue size")):
        key = {"issue_size": "total_issue_cr"}.get(field, f"{field}_cr")
        amount = _money(terms.get(key), currency)
        issue[field] = (label, f"{amount} crore" if amount else "")
    if terms.get("open_date") and terms.get("close_date"):
        issue["offer_dates"] = ("Recorded offer window", f"{terms['open_date']} to {terms['close_date']}")
    return issue


def _curated_valuation_text(vp):
    if not isinstance(vp, dict):
        return ""
    comp = vp.get("company") or {}
    parts = []
    if comp.get("name"):
        pe = _number(comp.get("pe"))
        pb = _number(comp.get("pb"))
        metrics = ", ".join(x for x in (f"P/E {pe}×" if pe else "", f"P/B {pb}×" if pb else "") if x)
        if metrics:
            parts.append(f"{comp['name']} ({vp.get('sector', 'Peers')}): {metrics}")
    peers = []
    for row in (vp.get("peers") or ())[:4]:
        pe = _number(row.get("pe"))
        pb = _number(row.get("pb"))
        opm = _number(row.get("op_margin_pct"))
        bits = ", ".join(x for x in (f"P/E {pe}×" if pe else "", f"P/B {pb}×" if pb else "", f"OPM {opm}%" if opm else "") if x)
        if row.get("name") and bits:
            peers.append(f"{row['name']} ({bits})")
    if peers:
        parts.append("Peers: " + "; ".join(peers))
    return ". ".join(parts)


def _v2_valuation_text(peers_ds, sector=""):
    rows = (peers_ds or {}).get("rows") or ()
    if not rows:
        return ""
    parts = []
    for row in rows[:5]:
        pe = _number(row.get("pe"))
        pb = _number(row.get("pb"))
        opm = _number(row.get("op_margin_pct"))
        bits = ", ".join(x for x in (f"P/E {pe}×" if pe else "", f"P/B {pb}×" if pb else "", f"OPM {opm}%" if opm else "") if x)
        tag = "Subject" if row.get("role") == "subject" else "Peer"
        if row.get("name") and bits:
            parts.append(f"{tag} {row['name']} ({bits})")
    return (f"{sector}: " if sector and parts else "") + "; ".join(parts)


def _news_payload(asset_id):
    from portal.backend.daily_briefing import asset_news
    from stock_analysis.news.feeds import canonical_url

    update = asset_news(asset_id)
    if not update or update.get("evidence_format") != "attributed_headlines_v1":
        return None
    links = []
    if has_request_context():
        links.append(("Published briefing", url_for("analysis.analysis_briefing", id=update["briefing_id"])))
    for item in (update.get("items") or ())[:3]:
        url = canonical_url(item.get("url", ""))
        if url and url.startswith("https://"):
            links.append((item.get("source") or "Original report", url))
    return {**update, "summary": update.get("context") or update.get("summary"), "links": tuple(links)}


def _add_chapter_evidence(add, chapters):
    for anchor, chapter in chapters.items():
        refs = chapter.get("refs") or ()
        label = chapter.get("question") or chapter.get("short") or anchor
        kind = "risk" if anchor == "risks_rhp" else "passage"
        for key in ("answer", "lesson", "extra"):
            if chapter.get(key):
                add(anchor, label, kind, text=chapter[key], refs=refs)
        kf = chapter.get("key_number") or chapter.get("key_figure")
        if isinstance(kf, dict) and kf.get("value"):
            note = kf.get("label") or kf.get("note") or ""
            add(anchor, label, kind, text=f"{kf['value']}" + (f" — {note}" if note else ""), refs=refs)
        for step in chapter.get("flow") or ():
            if isinstance(step, (list, tuple)) and len(step) >= 2:
                add(anchor, label, "passage", text=f"{step[0]}: {step[1]}", refs=refs)
        for drv in chapter.get("drivers") or ():
            if isinstance(drv, (list, tuple)) and len(drv) >= 2:
                effect = f" ({drv[2]})" if len(drv) >= 3 and drv[2] else ""
                add(anchor, str(drv[0]), "driver", text=f"{drv[1]}{effect}", refs=refs)
        _add_block_evidence(add, anchor, label, kind, refs, chapter.get("blocks") or ())
        if chapter.get("body_html"):
            parser = ChapterText()
            parser.feed(chapter["body_html"])
            for passage in parser.parts:
                add(anchor, label, kind, text=passage, refs=refs)
        for term_id in chapter.get("terms") or ():
            term = get_glossary_entry(term_id)
            if term:
                add(anchor, term.term, "definition", text=term.short_definition)


def _add_block_evidence(add, anchor, label, kind, refs, blocks):
    for block in blocks:
        btype = block.get("type")
        brefs = block.get("refs") or refs
        for field, role in (("optimism", "strength"), ("caution", "risk"), ("watch", "watch")):
            b_label = "What the research tracks and watches" if role == "watch" else label
            for item in block.get(field) or ():
                add(anchor, b_label, role, text=item, refs=brefs)
        for sc in block.get("scenarios") or ():
            if isinstance(sc, dict) and sc.get("text"):
                sc_name = sc.get("name") or str(sc.get("case", "")).title()
                add(anchor, label, "scenario", text=f"{sc_name} case: {sc['text']}", refs=brefs)
        for field in ("text", "body"):
            if btype in {"paragraph", "callout", "bullets", "prose", "lesson"} and block.get(field):
                add(anchor, label, kind, text=block[field], refs=brefs)
        if btype == "bullets":
            b_kind = "takeaway" if anchor == "takeaways" else kind
            for item in block.get("items") or ():
                if item:
                    add(anchor, label, b_kind, text=item, refs=brefs)
        elif btype == "flow":
            for step in block.get("steps") or ():
                if isinstance(step, dict) and step.get("label") and step.get("text"):
                    add(anchor, label, "passage", text=f"{step['label']}: {step['text']}", refs=brefs)
        elif btype == "drivers":
            for row in block.get("rows") or ():
                if isinstance(row, dict) and row.get("driver") and row.get("mechanism"):
                    reading = f" ({row['reading']})" if row.get("reading") else ""
                    effect = f" — {row['effect']}" if row.get("effect") else ""
                    add(anchor, row["driver"], "driver", text=f"{row['driver']}{reading}: {row['mechanism']}{effect}", refs=brefs)
        elif btype == "timeline":
            for ev in block.get("events") or ():
                if isinstance(ev, dict) and ev.get("title") and ev.get("text"):
                    when = f"{ev['when']} · " if ev.get("when") else ""
                    add(anchor, ev["title"], kind, text=f"{when}{ev['title']}: {ev['text']}", refs=ev.get("refs") or brefs)
        elif btype == "table":
            cols, rows = block.get("columns") or (), block.get("rows") or ()
            if cols and rows:
                summary_rows = [
                    ", ".join(f"{c}: {v if v is not None else '—'}" for c, v in zip(cols, row))
                    for row in rows[:6]
                ]
                cap = block.get("caption") or label
                add(anchor, cap, "passage", text=f"{cap} — " + " | ".join(summary_rows), refs=brefs)


def _add_curated_evidence(add, story, research, chapters, first_anchor, name):
    for ev in story.get("events") or ():
        if isinstance(ev, dict) and ev.get("title") and ev.get("text"):
            when = ev.get("date") or ev.get("when") or ""
            add("news", ev["title"], "passage", text=f"{when} · {ev['title']}: {ev['text']}".strip(" ·"))
    demand_blk = story.get("demand") or {}
    for row in demand_blk.get("rows") or ():
        if isinstance(row, (list, tuple)) and len(row) >= 2:
            add("demand", demand_blk.get("title") or "Demand breakdown", "passage",
                text=f"{row[0]}: {row[1]} tonnes", refs=(demand_blk["source"],) if demand_blk.get("source") else ())
    stat_anchor = "contract" if "contract" in chapters else first_anchor
    for st in story.get("stats") or ():
        if isinstance(st, dict) and st.get("label") and st.get("value"):
            note = f" ({st['note']})" if st.get("note") else ""
            add(stat_anchor, st["label"], "passage", text=f"{st['label']}: {st['value']}{note}")
    val_txt = _curated_valuation_text(story.get("valuation_peers"))
    if val_txt and "valuation" in chapters:
        add("valuation", "Valuation and peers", "passage", text=val_txt)
    for row in (story.get("shareholding") or {}).get("quarters") or ():
        val = _number(row.get("promoters_pct"))
        if val and row.get("quarter"):
            add("shareholding", "Promoter holding", "metric", metric="promoter_holding",
                value=f"{val}%", period=row["quarter"], basis=(story.get("shareholding") or {}).get("source", ""))
    if research.get("watch"):
        add("verdict", "What the research tracks and watches", "watch", text=research["watch"])
    drv_anchor = "drivers" if "drivers" in chapters else "verdict"
    for title, detail in research.get("drivers") or ():
        add(drv_anchor, title, "driver", text=f"{title}: {detail}")
    for key in ("overview", "why"):
        if research.get(key):
            add(first_anchor, f"About {name}", "passage", text=research[key])
    if research.get("history_reading"):
        hist_anchor = "growth" if "growth" in chapters else ("demand" if "demand" in chapters else first_anchor)
        add(hist_anchor, "Performance summary", "passage", text=research["history_reading"])
    for date_label, passage in research.get("news") or ():
        add("news", date_label, "passage", text=passage)


def _add_v2_supplemental_evidence(add, story, datasets, chapters, first_anchor):
    v2_val = _v2_valuation_text(datasets.get("peers"), sector=story.get("industry", ""))
    if v2_val and "valuation" in chapters:
        add("valuation", "Valuation and peers", "passage", text=v2_val, refs=(datasets.get("peers") or {}).get("refs") or ())
    for row in (datasets.get("ownership_transition") or {}).get("rows") or ():
        pre, post = _number(row.get("pre_issue_pct")), _number(row.get("post_issue_pct"))
        if row.get("holder_group"):
            add("ownership_lockin", "Ownership transition", "passage",
                text=f"{row['holder_group']}: pre-issue {pre or '—'}%, post-issue {post or '—'}%",
                refs=(datasets.get("ownership_transition") or {}).get("refs") or ())
    for row in (datasets.get("lockin_schedule") or {}).get("rows") or ():
        if row.get("category") and row.get("lockin_period"):
            add("ownership_lockin", "Lock-in schedule", "passage",
                text=f"{row['category']} ({row.get('shares_or_pct', '')}): {row['lockin_period']}",
                refs=(datasets.get("lockin_schedule") or {}).get("refs") or ())
    bal_anchor = "demand" if "demand" in chapters else ("supply" if "supply" in chapters else first_anchor)
    for row in (datasets.get("balances") or {}).get("rows") or ():
        if row.get("group") and row.get("measure"):
            val = _number(row.get("value"))
            add(bal_anchor, row.get("measure", "Balance"), "passage",
                text=f"{row.get('period', '')} {row.get('geography', '')} {row['group']} · {row['measure']}: {val or '—'} {row.get('unit', '')}".strip(),
                refs=(datasets.get("balances") or {}).get("refs") or ())


def _add_metric_evidence(add, story, datasets, currency, as_of, name):
    annuals = datasets.get("annuals") or story.get("fundamentals") or {}
    annual_refs = annuals.get("refs") or ((annuals["source"],) if annuals.get("source") else ())
    basis = str(annuals.get("basis") or story.get("reporting_basis") or "")
    for row in annuals.get("rows") or ():
        period = str(row.get("year", ""))
        for field, (label, anchor) in FINANCIALS.items():
            value = _money(row.get(field), currency)
            if value and annual_refs and period:
                add(anchor, label, "metric", refs=annual_refs, metric="cash_flow" if field == "operating_cash_flow" else field,
                    value=f"{value} crore", period=period, basis=basis)
        if annual_refs and period and _number(row.get("sales")) and row["sales"] > 0 and _number(row.get("operating_profit")):
            values = {key: row.get(key) if type(row.get(key)) in (int, float) else 0 for key in FINANCIALS}
            margin = build_fundamental_story([{"year": period, **values}], subject=name)["operating_margin_pct"][0]
            add("profit", "Operating margin", "metric", refs=annual_refs, metric="operating_margin",
                value=f"{margin:g}%", period=period, basis=f"{basis} · operating profit ÷ sales × 100".strip(" ·"))
    holding = datasets.get("ownership") or {}
    for row in holding.get("rows") or ():
        value = _number(row.get("promoter_pct"))
        if value and holding.get("refs") and row.get("quarter_end"):
            add("shareholding", "Promoter holding", "metric", refs=holding["refs"], metric="promoter_holding",
                value=f"{value}%", period=row["quarter_end"], basis=holding.get("basis", ""))
    terms = datasets.get("issue_terms") or {}
    for metric, (label, value) in _issue_terms(terms, currency).items():
        if value and terms.get("refs"):
            add("issue_structure", label, "metric", refs=terms["refs"], metric=metric, value=value,
                period=str(as_of or ""), basis=str(terms.get("basis") or "Offer document"))
    for row in (datasets.get("objects_of_issue") or {}).get("rows") or ():
        amount = _money(row.get("amount_cr"), currency)
        if row.get("object") and amount:
            add("issue_structure", "Use of proceeds", "passage", text=f"{row['object']} · {amount} crore",
                refs=datasets["objects_of_issue"].get("refs") or ())
    specification = datasets.get("contract_spec") or story.get("lot") or story.get("contract_spec") or {}
    quote, lot = (_number(specification.get(key)) for key in ("quote_quantity", "lot_quantity"))
    if quote and lot and specification.get("physical_unit"):
        unit = specification["physical_unit"]
        add("contract", "Contract unit and lot size", "metric", refs=specification.get("refs") or (), metric="contract_unit",
            value=f"Quoted per {quote} {unit}. One lot contains {lot} {unit}.", period=str(as_of or ""))


def _other_asset_names(asset_id, name, aliases):
    other_assets = []
    for item in repo.list_assets():
        asset = item["asset"]
        if asset["asset_id"] == asset_id:
            continue
        if asset["name"].casefold() != name.casefold():
            other_assets.append(asset["name"])
        symbol = ((STORIES.get(asset["asset_id"]) or {}).get("market") or {}).get("symbol")
        if not symbol and ": " in asset.get("exchange", ""):
            symbol = asset["exchange"].split(": ", 1)[1]
        if symbol and len(symbol.split(".")[0]) > 2 and symbol.split(".")[0].casefold() not in " ".join(aliases).casefold():
            other_assets.append(symbol.split(".")[0])
    return tuple(other_assets)


def _build_admin_context(asset_id, story, datasets, curated, news_update):
    from datetime import date, datetime
    from portal.backend.admin_signals import evaluate_single_admin_signal
    from portal.backend.analysis_market import IST, market_config_for
    from portal.backend.story_view_model import _build_market_from_v2

    admin_sig = evaluate_single_admin_signal(asset_id)
    mkt = repo.get_market_snapshot(asset_id)
    feed = market_config_for(asset_id, story)
    if mkt and (not feed or mkt.get("symbol") != feed["symbol"]
                or bool(mkt.get("is_proxy")) != bool(feed.get("is_proxy"))):
        mkt = None
    if mkt is None and story.get("format") == "v2" and datasets.get("market"):
        mkt = _build_market_from_v2(datasets["market"])
    if mkt:
        try:
            observed = date.fromisoformat((mkt.get("last") or {}).get("date") or "")
            if observed > datetime.now(IST).date():
                mkt = None
        except (TypeError, ValueError):
            mkt = None
    peers = (story.get("valuation_peers") if curated else datasets.get("peers")) or {}
    source_rows = ([{**(peers.get("company") or {}), "role": "subject"}, *(peers.get("peers") or ())]
                   if curated else peers.get("rows") or [])
    values = []
    for row in sorted(source_rows, key=lambda row: row.get("role") != "subject")[:5]:
        if row.get("name"):
            vals = tuple(f"{number}{unit}" if (number := _number(row.get(key))) else "—"
                         for key, unit in (("pe", "×"), ("pb", "×"), ("op_margin_pct", "%")))
            if any(value != "—" for value in vals):
                values.append((row.get("role") or "peer", row["name"], *vals))
    tracker_href = url_for("analysis.admin_signals_view") if has_request_context() else ""
    ctx = AdminContext(
        signal=admin_sig, market=mkt, news=news_update, call_tracker_href=tracker_href,
        valuation_rows=tuple(values), valuation_date=str(peers.get("as_of") or peers.get("date") or ""),
        source_anchors=tuple(chapter["id"] for chapter in story.get("chapters", ())
                             if chapter["id"] in {"chart", "outlook", "verdict", "valuation", "news"}),
    )
    return ctx, [admin_sig, mkt, (news_update or {}).get("briefing_id")]


def load_research(asset_id, *, include_news=False, include_admin=False):
    imported = None if asset_id in STORIES else repo.get_imported_story(asset_id, exact=True)
    curated = None if imported else STORIES.get(asset_id)
    if imported:
        story = imported["story"]
        research, name = story, imported["stock_name"]
        as_of = story.get("research_date") or str(imported.get("published_at") or "")[:10]
        asset_type = story.get("asset_type", "equity")
        sources = {str(source.get("id")): f"source-{index}" for index, source in enumerate(story.get("sources") or (), 1)}
    elif curated:
        bundle = repo.get_asset_bundle(asset_id)
        if not bundle:
            return None
        story, research = curated, RESEARCH_PROFILES[asset_id]
        name, asset_type, as_of = bundle["asset"]["name"], bundle["asset"]["asset_type"], research["reviewed"]
        sources = {str(number): f"source-{number}" for number, _, _ in research["sources"]}
    else:
        return None

    evidence = []
    chapters = {chapter["id"]: chapter for chapter in story.get("chapters", ())}
    first_anchor = next(iter(chapters), "business")
    currency = story.get("currency", "INR")
    datasets = story.get("datasets") or {}

    def add(anchor, label, kind, *, text="", refs=(), links=(), **typed):
        if anchor not in chapters and anchor != "news":
            return
        if not isinstance(text, str) or len(text) > 2400:
            return
        anchors = tuple(dict.fromkeys(sources[str(ref)] for ref in [*refs, *CITE.findall(text)] if str(ref) in sources))
        clean = normalize(CITE.sub("", text))
        checker = safe_text if kind == "news" else safe_story_text
        if not checker(" ".join([label, clean, *typed.values()])):
            return
        evidence.append(Evidence(f"E{len(evidence)+1}", anchor, label, kind, clean, anchors, links=links, **typed))

    if story.get("hook"):
        add(first_anchor, f"About {name}", "passage", text=story["hook"])
    _add_chapter_evidence(add, chapters)
    for key, kind, lbl in (
        ("optimism", "strength", "Research findings"),
        ("caution", "risk", "Research findings"),
        ("watch", "watch", "What the research tracks and watches"),
    ):
        for passage in story.get(key) or ():
            add("verdict", lbl, kind, text=passage)
    for sc in story.get("scenarios") or ():
        if isinstance(sc, dict) and sc.get("text"):
            sc_name = sc.get("name") or str(sc.get("case", "")).title()
            add("verdict", "Scenarios", "scenario", text=f"{sc_name} case: {sc['text']}")
    takeaway_anchor = "takeaways" if "takeaways" in chapters else "verdict"
    for item in story.get("takeaways") or ():
        add(takeaway_anchor, "Key takeaways", "takeaway", text=item)
    for kpi in story.get("kpis") or ():
        if isinstance(kpi, dict) and kpi.get("label") and kpi.get("value"):
            note = f" ({kpi['note']})" if kpi.get("note") else ""
            add(first_anchor, kpi["label"], "passage", text=f"{kpi['label']}: {kpi['value']}{note}", refs=kpi.get("refs") or ())
    if curated:
        _add_curated_evidence(add, story, research, chapters, first_anchor, name)
    else:
        _add_v2_supplemental_evidence(add, story, datasets, chapters, first_anchor)
    _add_metric_evidence(add, story, datasets, currency, as_of, name)

    news_update = _news_payload(asset_id) if (include_news or include_admin) else None
    if include_news and news_update:
        from stock_analysis.news.feeds import canonical_url
        for item in news_update["items"]:
            url = canonical_url(item.get("url", ""))
            if not url or not url.startswith("https://"):
                continue
            links = tuple(x for x in (
                ("Published briefing", news_update["links"][0][1]) if news_update.get("links") and news_update["links"][0][0] == "Published briefing" else None,
                ("Original report", url),
            ) if x)
            add("news", "Published news", "news",
                text=f"{item['title']} — {item['source']} · {item['published_human']} IST", links=links)

    if not evidence:
        return None
    aliases = (name, story.get("listing") or story.get("kicker") or "")
    other_assets = _other_asset_names(asset_id, name, aliases)
    admin_ctx, sig_stamp = _build_admin_context(asset_id, story, datasets, curated, news_update) if include_admin else (None, None)
    revision = sha256(
        json.dumps([story, research, [vars(item) for item in evidence], sig_stamp], ensure_ascii=False, sort_keys=True).encode()
    ).hexdigest()
    return Research(asset_id, revision, name, str(as_of or ""), tuple(evidence), aliases, other_assets, asset_type, admin=admin_ctx)


def enabled(*, is_admin):
    if not current_app.config["RESEARCH_CHAT_ENABLED"]:
        return False
    return is_admin or current_app.config["RESEARCH_CHAT_READERS_ENABLED"]


def current_research(asset_id, *, is_admin=None):
    admin = bool(session.get("admin")) if is_admin is None else bool(is_admin)
    if not enabled(is_admin=admin):
        return None
    return load_research(
        asset_id,
        include_news=current_app.config["RESEARCH_CHAT_NEWS_ENABLED"],
        include_admin=admin,
    )


def _serializer():
    return URLSafeTimedSerializer(current_app.secret_key, salt="analysis-research-chat")


def _binding(research, *, is_admin=False):
    role = "admin" if is_admin else "client"
    return [research.asset_id, research.revision, role, credential_version(current_app.secret_key, session.get("sid", ""))]


def sign_context(research, topic=None, *, is_admin=False):
    return _serializer().dumps({"page": _binding(research, is_admin=is_admin), "topic": list(topic) if topic else None})


def read_context(token, research, *, is_admin=False):
    try:
        data = _serializer().loads(token, max_age=1800)
    except BadSignature:
        return False, None
    if data.get("page") != _binding(research, is_admin=is_admin):
        return False, None
    topic = data.get("topic")
    return True, tuple(topic) if topic else None


def _published_starters(research):
    specific = {
        "equity": "What was the latest reported net profit?",
        "commodity": "What is the contract unit?",
        "ipo": "What are the recorded offer terms and lot size?",
    }
    candidates = [
        specific.get(research.asset_type, "What does this business do?"),
        "What are the main risks?",
        "What factors does the research track?",
        "What does this business do?",
        "What are the key takeaways?",
    ]
    seen_labels = []
    for item in research.evidence:
        if item.label.endswith("?") and item.label not in seen_labels:
            seen_labels.append(item.label)
    candidates.extend(seen_labels)
    chosen = []
    for question in candidates:
        if question in chosen:
            continue
        if answer(research, question, choose=None, is_admin=False).kind == "answered":
            chosen.append(question)
        if len(chosen) == 3:
            break
    return chosen


def chat_ui(asset_id):
    is_admin = bool(session.get("admin"))
    research = current_research(asset_id, is_admin=is_admin)
    if research is None:
        return None
    starters = _published_starters(research)
    if is_admin:
        admin_starter = "Can this be bought right now?"
        if answer(research, admin_starter, choose=None, is_admin=True).kind == "answered":
            starters.append(admin_starter)
    return {
        "context": sign_context(research, is_admin=is_admin),
        "asset_id": asset_id,
        "name": research.name,
        "as_of": research.as_of,
        "is_admin": is_admin,
        "starters": tuple(starters),
    }
