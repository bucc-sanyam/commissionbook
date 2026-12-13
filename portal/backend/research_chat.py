"""Build a reader-safe view of one published research story."""

from hashlib import sha256
from html.parser import HTMLParser
import json
import math
import re

from flask import current_app, session, url_for
from itsdangerous import BadSignature, URLSafeTimedSerializer

from portal.backend import analysis_repository as repo
from portal.backend.research_profiles import RESEARCH_PROFILES
from portal.backend.research_stories import STORIES
from portal.backend.security import credential_version
from stock_analysis.calculations.fundamentals import build_fundamental_story
from stock_analysis.chat import Evidence, Research
from stock_analysis.chat.policy import normalize, safe_text
from stock_analysis.learning import get_glossary_entry

CITE = re.compile(r"\[([A-Za-z0-9_-]+)\]")
FINANCIALS = {
    "sales": ("Revenue", "growth"),
    "operating_profit": ("Operating profit", "profit"),
    "net_profit": ("Net profit", "profit"),
    "operating_cash_flow": ("Operating cash flow", "cash"),
}
TEXT_CHAPTERS = {"business", "growth", "profit", "cash", "shareholding", "ownership_lockin", "news",
                 "drivers", "supply", "demand", "contract", "risks_rhp", "issue_structure", "takeaways", "verdict"}


class ChapterText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.hidden += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style"} and self.hidden:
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


def load_research(asset_id, *, include_news=False):
    imported = None if asset_id in STORIES else repo.get_imported_story(asset_id, exact=True)
    curated = None if imported else STORIES.get(asset_id)
    if imported:
        story = imported["story"]
        research = story
        name = imported["stock_name"]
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
    currency = story.get("currency", "INR")
    datasets = story.get("datasets") or {}

    def add(anchor, label, kind, *, text="", refs=(), links=(), **typed):
        if anchor not in chapters and anchor != "news":
            return
        if not isinstance(text, str) or len(text) > 1200:
            return
        anchors = tuple(dict.fromkeys(sources[str(ref)] for ref in [*refs, *CITE.findall(text)] if str(ref) in sources))
        clean = normalize(CITE.sub("", text))
        if not safe_text(" ".join([label, clean, *typed.values()])):
            return
        evidence.append(Evidence(f"E{len(evidence)+1}", anchor, label, kind, clean, anchors, links=links, **typed))

    for anchor, chapter in chapters.items():
        if anchor not in TEXT_CHAPTERS and not re.fullmatch(r"ch_\d+", anchor):
            continue
        refs = chapter.get("refs") or ()
        label = chapter.get("question") or chapter.get("short") or anchor
        kind = "risk" if anchor == "risks_rhp" else "passage"
        for key in ("answer", "lesson", "extra"):
            value = chapter.get(key)
            if value:
                add(anchor, label, kind, text=value, refs=refs)
        for block in chapter.get("blocks") or ():
            for field, role in (("optimism", "strength"), ("caution", "risk"), ("watch", "risk")):
                for item in block.get(field) or ():
                    add(anchor, label, role, text=item, refs=block.get("refs") or refs)
            for field in ("text", "body"):
                if block.get("type") in {"paragraph", "callout", "bullets", "prose", "lesson"} and block.get(field):
                    add(anchor, label, kind, text=block[field], refs=block.get("refs") or refs)
        if chapter.get("body_html"):
            parser = ChapterText()
            parser.feed(chapter["body_html"])
            for passage in parser.parts:
                if not re.search(r"\d", passage):
                    add(anchor, label, kind, text=passage, refs=refs)
        for term_id in chapter.get("terms") or ():
            term = get_glossary_entry(term_id)
            if term:
                add(anchor, term.term, "definition", text=term.short_definition)

    for key, kind in (("optimism", "strength"), ("caution", "risk"), ("watch", "risk")):
        for passage in story.get(key) or ():
            add("verdict", "Research findings", kind, text=passage)
    if curated:
        for date_label, passage in research.get("news") or ():
            add("news", date_label, "passage", text=passage)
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

    if include_news:
        from portal.backend.daily_briefing import asset_news
        from stock_analysis.news.feeds import canonical_url
        update = asset_news(asset_id)
        if update and update.get("evidence_format") == "attributed_headlines_v1":
            for item in update["items"]:
                url = canonical_url(item.get("url", ""))
                if not url or not url.startswith("https://"):
                    continue
                links = (("Published briefing", url_for("analysis.analysis_briefing", id=update["briefing_id"])),
                         ("Original report", url))
                add("news", "Published news", "news",
                    text=f"{item['source']} reported {item['title']} · {item['published_human']} IST", links=links)

    if not evidence:
        return None
    aliases = (name, story.get("listing") or story.get("kicker") or "")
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
    revision = sha256(json.dumps([story, research, [vars(item) for item in evidence]], ensure_ascii=False, sort_keys=True).encode()).hexdigest()
    return Research(asset_id, revision, name, str(as_of or ""), tuple(evidence), aliases, tuple(other_assets), asset_type)


def enabled(*, is_admin):
    if not current_app.config["RESEARCH_CHAT_ENABLED"]:
        return False
    return is_admin or current_app.config["RESEARCH_CHAT_READERS_ENABLED"]


def current_research(asset_id):
    if not enabled(is_admin=bool(session.get("admin"))):
        return None
    return load_research(asset_id, include_news=current_app.config["RESEARCH_CHAT_NEWS_ENABLED"])


def _serializer():
    return URLSafeTimedSerializer(current_app.secret_key, salt="analysis-research-chat")


def _binding(research):
    return [research.asset_id, research.revision, credential_version(current_app.secret_key, session.get("sid", ""))]


def sign_context(research, topic=None):
    return _serializer().dumps({"page": _binding(research), "topic": list(topic) if topic else None})


def read_context(token, research):
    try:
        data = _serializer().loads(token, max_age=1800)
    except BadSignature:
        return False, None
    if data.get("page") != _binding(research):
        return False, None
    topic = data.get("topic")
    return True, tuple(topic) if topic else None


def chat_ui(asset_id):
    research = current_research(asset_id)
    if research is None:
        return None
    specific = {
        "equity": "What was the latest reported net profit?",
        "commodity": "What is the contract unit?",
        "ipo": "What are the recorded offer terms and lot size?",
    }
    return {"context": sign_context(research), "asset_id": asset_id, "name": research.name, "as_of": research.as_of,
            "starters": (specific.get(research.asset_type, "What does this business do?"),
                         "What are the main risks?", "What factors does the research track?")}
