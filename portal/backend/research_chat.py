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
from stock_analysis.chat.policy import normalize, safe_story_text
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
    ref_price = next((terms.get(k) for k in ("final_offer_price", "fixed_offer_price", "price_band_high", "price_band_low")
                      if isinstance(terms.get(k), (int, float)) and not isinstance(terms.get(k), bool)), None)
    post_shares = terms.get("post_issue_shares_cr")
    if ref_price and isinstance(post_shares, (int, float)) and not isinstance(post_shares, bool) and post_shares > 0:
        issue["market_cap"] = ("Implied post-issue market cap", f"{_money(round(ref_price * post_shares, 1), currency)} crore")
    quota_parts = [f"{_number(terms[k])}% {lbl}" for k, lbl in (("qib_pct", "QIB"), ("nii_pct", "NII"), ("retail_pct", "Retail"))
                   if isinstance(terms.get(k), (int, float)) and not isinstance(terms.get(k), bool)]
    if quota_parts:
        issue["quota_split"] = ("Category quotas", " · ".join(quota_parts))
    if terms.get("registrar"):
        issue["registrar"] = ("Registrar", str(terms["registrar"]).strip())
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
        ev = _number(row.get("ev_ebitda"))
        de = _number(row.get("debt_to_equity"))
        sg = _number(row.get("sales_growth_pct"))
        opm = _number(row.get("op_margin_pct"))
        roce = _number(row.get("roce_pct"))
        bits = ", ".join(x for x in (
            f"P/E {pe}×" if pe else "",
            f"P/B {pb}×" if pb else "",
            f"EV/EBITDA {ev}×" if ev else "",
            f"D/E {de}×" if de else "",
            f"Sales growth {sg}%" if sg else "",
            f"OPM {opm}%" if opm else "",
            f"ROCE {roce}%" if roce else "",
        ) if x)
        tag = "Subject" if row.get("role") == "subject" else "Peer"
        if row.get("name") and bits:
            parts.append(f"{tag} {row['name']} ({bits})")
    return (f"{sector}: " if sector and parts else "") + "; ".join(parts)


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
        if btype == "timeline":
            if anchor != "risks_rhp":
                continue
            for ev in block.get("events") or ():
                if isinstance(ev, dict) and ev.get("title") and ev.get("text"):
                    when = str(ev.get("date") or ev.get("when") or "").strip()
                    prefix = f"{when} · " if when else ""
                    add(anchor, label, kind, text=f"{prefix}{ev['title']}: {ev['text']}", refs=ev.get("refs") or brefs)
            continue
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


def _add_v2_supplemental_evidence(add, story, datasets, chapters, first_anchor):
    v2_val = _v2_valuation_text(datasets.get("peers"), sector=story.get("industry", ""))
    if v2_val and "valuation" in chapters:
        add("valuation", "Valuation and peers", "passage", text=v2_val, refs=(datasets.get("peers") or {}).get("refs") or ())
    for row in (datasets.get("ownership_transition") or {}).get("rows") or ():
        pre, post = _number(row.get("pre_issue_pct")), _number(row.get("post_issue_pct"))
        ofs, waca = _number(row.get("ofs_cr")), _number(row.get("waca_per_share"))
        if row.get("holder_group"):
            bits = [f"pre-issue {pre or '—'}%", f"post-issue {post or '—'}%"]
            if ofs:
                bits.append(f"OFS ₹{ofs} Cr")
            if waca:
                bits.append(f"WACA ₹{waca}/share")
            add("ownership_lockin", "Ownership transition", "passage",
                text=f"{row['holder_group']}: " + ", ".join(bits),
                refs=(datasets.get("ownership_transition") or {}).get("refs") or ())
    for row in (datasets.get("lockin_schedule") or {}).get("rows") or ():
        if row.get("category") and row.get("lockin_period"):
            note = f" ({row['unlock_note']})" if row.get("unlock_note") else ""
            add("ownership_lockin", "Lock-in schedule", "passage",
                text=f"{row['category']} ({row.get('shares_or_pct', '')}): {row['lockin_period']}{note}",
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


def _build_admin_context(asset_id, story, datasets, curated):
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
        signal=admin_sig, market=mkt, call_tracker_href=tracker_href,
        valuation_rows=tuple(values), valuation_date=str(peers.get("as_of") or peers.get("date") or ""),
        source_anchors=tuple(chapter["id"] for chapter in story.get("chapters", ())
                             if chapter["id"] in {"chart", "outlook", "verdict", "valuation"}),
    )
    return ctx, [admin_sig, mkt]


def load_research(asset_id, *, include_news=False, include_admin=False):
    """Build research-only evidence. The legacy include_news argument has no effect."""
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
    chapters = {chapter["id"]: chapter for chapter in story.get("chapters", ())
                if chapter["id"] not in {"news", "timeline"}}
    first_anchor = next(iter(chapters), "business")
    currency = story.get("currency", "INR")
    datasets = story.get("datasets") or {}
    sub_ds = datasets.get("subscription") if asset_type == "ipo" else None
    valid_anchors = set(chapters)
    if isinstance(sub_ds, dict) and sub_ds.get("rows"):
        valid_anchors.add("subscription")

    def add(anchor, label, kind, *, text="", refs=(), **typed):
        if anchor not in valid_anchors:
            return
        if not isinstance(text, str) or len(text) > 2400:
            return
        anchors = tuple(dict.fromkeys(sources[str(ref)] for ref in [*refs, *CITE.findall(text)] if str(ref) in sources))
        clean = normalize(CITE.sub("", text))
        if not safe_story_text(" ".join([label, clean, *typed.values()])):
            return
        evidence.append(Evidence(f"E{len(evidence)+1}", anchor, label, kind, clean, anchors, **typed))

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
    if asset_type == "ipo":
        _add_ipo_subscription_evidence(add, datasets, as_of)
        _add_ipo_structured_evidence(add, datasets, as_of, currency)

    if not evidence:
        return None
    aliases = (name, story.get("listing") or story.get("kicker") or "")
    other_assets = _other_asset_names(asset_id, name, aliases)
    admin_ctx, sig_stamp = _build_admin_context(asset_id, story, datasets, curated) if include_admin else (None, None)
    revision = sha256(
        json.dumps([story, research, [vars(item) for item in evidence], sig_stamp], ensure_ascii=False, sort_keys=True).encode()
    ).hexdigest()
    return Research(asset_id, revision, name, str(as_of or ""), tuple(evidence), aliases, other_assets, asset_type, admin=admin_ctx)


def _fmt_sub_count(val):
    if isinstance(val, int) and not isinstance(val, bool):
        return f"{val:,}"
    if isinstance(val, float) and math.isfinite(val):
        return f"{int(val):,}" if val.is_integer() else f"{val:,.2f}".rstrip("0").rstrip(".")
    return "—"


def _add_ipo_subscription_evidence(add, datasets, as_of):
    sub = datasets.get("subscription")
    if not isinstance(sub, dict) or not sub.get("rows"):
        return
    as_of_label = str(sub.get("as_of") or as_of or "").strip()
    basis_parts = [sub.get("basis") or "IPO category subscription status"]
    if as_of_label and as_of_label not in basis_parts[0]:
        basis_parts.append(f"As of {as_of_label}")
    basis = " · ".join(basis_parts)
    refs = sub.get("refs") or ()
    for row in sub["rows"]:
        category = str(row.get("category") or "").strip()
        if not category:
            continue
        subs_cnt = row.get("subscribers_count")
        times = row.get("subscription_times")
        offered = row.get("shares_offered")
        bid = row.get("shares_bid")
        subs_str = f"{subs_cnt:,}" if isinstance(subs_cnt, int) and not isinstance(subs_cnt, bool) else "—"
        times_str = (
            f"{times:,.2f}x"
            if isinstance(times, (int, float)) and not isinstance(times, bool) and math.isfinite(times)
            else "—"
        )
        offered_str = _fmt_sub_count(offered)
        bid_str = _fmt_sub_count(bid)
        bits = []
        if subs_str != "—":
            bits.append(f"{subs_str} subscribers")
        if times_str != "—":
            bits.append(f"{times_str} subscribed")
        if offered_str != "—" or bid_str != "—":
            bits.append(f"offered {offered_str} / bid {bid_str} shares")
        detail = ", ".join(bits) if bits else "status not disclosed"
        add(
            "subscription",
            category,
            "metric",
            text=f"{category} IPO subscription: {detail}",
            refs=refs,
            metric="ipo_subscription",
            value=f"{subs_str}|{times_str}|{offered_str}|{bid_str}",
            period=as_of_label,
            basis=basis,
        )


def _add_ipo_structured_evidence(add, datasets, as_of, currency):
    obj_ds = datasets.get("objects_of_issue") or {}
    obj_basis = str(obj_ds.get("basis") or "Use of net fresh proceeds")
    obj_refs = obj_ds.get("refs") or ()
    for row in obj_ds.get("rows") or ():
        obj_name = str(row.get("object") or "").strip()
        if not obj_name:
            continue
        amt = f"₹{_fmt_sub_count(row.get('amount_cr'))}" if row.get("amount_cr") is not None else "—"
        pct = f"{_number(row.get('pct_of_net_fresh'))}%" if row.get("pct_of_net_fresh") is not None else "—"
        cat = str(row.get("category") or "other").replace("_", " ").title()
        add("issue_structure", obj_name, "metric", text=f"Object: {obj_name} ({cat}) — {amt} Cr ({pct})",
            refs=obj_refs, metric="ipo_objects", value=f"{cat}|{amt}|{pct}", period=str(as_of or ""), basis=obj_basis)

    lock_ds = datasets.get("lockin_schedule") or {}
    lock_basis = str(lock_ds.get("basis") or "SEBI ICDR lock-in schedule")
    lock_refs = lock_ds.get("refs") or ()
    for row in lock_ds.get("rows") or ():
        cat = str(row.get("category") or "").strip()
        if not cat:
            continue
        pool = str(row.get("shares_or_pct") or "—")
        period = str(row.get("lockin_period") or "—")
        note = str(row.get("unlock_note") or "—")
        add("ownership_lockin", cat, "metric", text=f"Lock-in: {cat} ({pool}) for {period} — {note}",
            refs=lock_refs, metric="ipo_lockin", value=f"{pool}|{period}|{note}", period=str(as_of or ""), basis=lock_basis)

    own_ds = datasets.get("ownership_transition") or {}
    own_basis = str(own_ds.get("basis") or "Pre and post-IPO shareholding & WACA")
    own_refs = own_ds.get("refs") or ()
    for row in own_ds.get("rows") or ():
        grp = str(row.get("holder_group") or "").strip()
        if not grp:
            continue
        pre = f"{_number(row.get('pre_issue_pct'))}%" if row.get("pre_issue_pct") is not None else "—"
        ofs = f"₹{_fmt_sub_count(row.get('ofs_cr'))}" if row.get("ofs_cr") is not None else "—"
        post = f"{_number(row.get('post_issue_pct'))}%" if row.get("post_issue_pct") is not None else "—"
        waca = f"₹{_number(row.get('waca_per_share'))}" if row.get("waca_per_share") is not None else "—"
        add("ownership_lockin", grp, "metric", text=f"Ownership {grp}: pre {pre}, OFS {ofs} Cr, post {post}, WACA {waca}",
            refs=own_refs, metric="ipo_ownership", value=f"{pre}|{ofs}|{post}|{waca}", period=str(as_of or ""), basis=own_basis)

    anc_ds = datasets.get("anchor_book") or {}
    anc_refs = anc_ds.get("refs") or ()
    if isinstance(anc_ds, dict) and anc_ds.get("rows"):
        summary_bits = []
        if anc_ds.get("anchor_amount_cr") is not None:
            summary_bits.append(f"Anchor book ₹{_fmt_sub_count(anc_ds['anchor_amount_cr'])} Cr")
        if anc_ds.get("qib_anchor_pct") is not None:
            summary_bits.append(f"{_number(anc_ds['qib_anchor_pct'])}% of QIB")
        if anc_ds.get("domestic_mf_pct") is not None:
            summary_bits.append(f"{_number(anc_ds['domestic_mf_pct'])}% domestic MFs")
        if anc_ds.get("top5_share_pct") is not None:
            summary_bits.append(f"top-5 concentration {_number(anc_ds['top5_share_pct'])}%")
        anc_basis = " · ".join(filter(None, [anc_ds.get("basis") or "Anchor book allotment", *summary_bits]))
        for row in anc_ds["rows"]:
            inv = str(row.get("investor") or "").strip()
            if not inv:
                continue
            cat = str(row.get("category") or "—")
            alloc = f"₹{_fmt_sub_count(row.get('allocation_cr'))}" if row.get("allocation_cr") is not None else "—"
            pct = f"{_number(row.get('pct_of_anchor'))}%" if row.get("pct_of_anchor") is not None else "—"
            add("issue_structure", inv, "metric", text=f"Anchor investor {inv} ({cat}): {alloc} Cr ({pct})",
                refs=anc_refs, metric="ipo_anchor", value=f"{cat}|{alloc}|{pct}", period=str(anc_ds.get("as_of") or as_of or ""), basis=anc_basis)

    res_ds = datasets.get("reservations") or {}
    res_basis = str(res_ds.get("basis") or "IPO category quotas and ticket limits")
    res_refs = res_ds.get("refs") or ()
    for row in res_ds.get("rows") or ():
        cat = str(row.get("category") or "").strip()
        if not cat:
            continue
        q = f"{_number(row.get('quota_pct'))}%" if row.get("quota_pct") is not None else "—"
        lots = f"{int(row['min_lots']):,}" if row.get("min_lots") is not None else "—"
        sh = f"{int(row['min_shares']):,}" if row.get("min_shares") is not None else "—"
        mn = _money(row.get("min_amount_rs"), currency) or "—"
        mx = _money(row.get("max_amount_rs"), currency) or "—"
        add("issue_structure", cat, "metric", text=f"Quota {cat}: {q}, min {lots} lots ({sh} shares, {mn})",
            refs=res_refs, metric="ipo_reservations", value=f"{q}|{lots}|{sh}|{mn}|{mx}", period=str(as_of or ""), basis=res_basis)


def enabled(*, is_admin):
    if not current_app.config["RESEARCH_CHAT_ENABLED"]:
        return False
    return is_admin or current_app.config["RESEARCH_CHAT_READERS_ENABLED"]


def current_research(asset_id, *, is_admin=None):
    admin = bool(session.get("admin")) if is_admin is None else bool(is_admin)
    if not enabled(is_admin=admin):
        return None
    return load_research(asset_id, include_admin=admin)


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
    ]
    if research.asset_type == "ipo" and any(e.metric == "ipo_subscription" for e in research.evidence):
        candidates.append("Show IPO subscribers by category")
    candidates.extend([
        "What are the main risks?",
        "What factors does the research track?",
        "What does this business do?",
        "What are the key takeaways?",
    ])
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
