"""Strict parser, semantic validator, and view-model normalizer for Portal Research JSON v2."""
from __future__ import annotations

import copy
import json
import math
import re
from datetime import date
from typing import Any, Optional
from urllib.parse import urlparse

from portal.backend.story_importer import (
    StoryImportError,
    make_asset_id,
    make_identity_key,
    normalize_stock_name,
)

EQUITY_CHAPTER_IDS = [
    "business",
    "growth",
    "profit",
    "cash",
    "valuation",
    "shareholding",
    "divergence",
    "chart",
    "news",
    "verdict",
    "takeaways",
    "outlook",
]

COMMODITY_CHAPTER_IDS = [
    "business",
    "demand",
    "drivers",
    "contract",
    "chart",
    "news",
    "verdict",
    "takeaways",
    "outlook",
]

IPO_CHAPTER_IDS = [
    "business",
    "issue_structure",
    "growth",
    "profit",
    "cash",
    "ownership_lockin",
    "valuation",
    "risks_rhp",
    "verdict",
    "takeaways",
]

CHAPTER_ACT_MAP = {
    "equity": {
        "business": 1,
        "growth": 2,
        "profit": 2,
        "cash": 2,
        "valuation": 2,
        "shareholding": 2,
        "divergence": 2,
        "chart": 3,
        "news": 3,
        "verdict": 4,
        "takeaways": 4,
        "outlook": 4,
    },
    "commodity": {
        "business": 1,
        "demand": 2,
        "drivers": 2,
        "contract": 2,
        "chart": 3,
        "news": 3,
        "verdict": 4,
        "takeaways": 4,
        "outlook": 4,
    },
    "ipo": {
        "business": 1,
        "issue_structure": 1,
        "growth": 2,
        "profit": 2,
        "cash": 2,
        "ownership_lockin": 2,
        "valuation": 2,
        "risks_rhp": 3,
        "verdict": 4,
        "takeaways": 4,
    },
}

_JSON_FENCE_RE = re.compile(r"```(?:json)?\s*\n?([\s\S]*?)\n?```", re.IGNORECASE)
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_SOURCE_ID_RE = re.compile(r"^S[1-9]\d*$")
_CURRENCY_RE = re.compile(r"^[A-Z]{3}$")
_FY_RE = re.compile(r"^FY\d{4}$")

_ROOT_REQUIRED = {
    "schema_version",
    "asset",
    "research_as_of",
    "hook",
    "financials_through",
    "reporting_basis",
    "kpis",
    "sources",
    "chapters",
    "datasets",
}
_ROOT_OPTIONAL = {"tracking"}
FEED_SYMBOL_RE = re.compile(r"^[A-Z0-9][A-Z0-9&-]{0,31}\.(NS|BO)$")
_VENUE_SUFFIX = {"NSE": "NS", "BSE": "BO"}
_EVENT_LABEL_MAX = 12
_SCENARIO_NAME_MAX = 40
_KEYWORD_MAX = 60
_FEED_LABEL_MAX = 60
_FEED_UNIT_MAX = 40
_PROXY_NOTE_MAX = 400
_ASSET_REQUIRED = {
    "type",
    "name",
    "venue",
    "symbol",
    "instrument",
    "contract",
    "currency",
    "quote_unit",
    "category",
}
_IPO_ASSET_REQUIRED = {
    "type",
    "name",
    "board",
    "icdr_route",
    "venue",
    "symbol",
    "instrument",
    "currency",
    "quote_unit",
    "category",
}
_IPO_ASSET_OPTIONAL = {"contract"}
_IPO_BOARDS = {"mainboard", "sme"}
_IPO_OFFER_STAGES = {
    "draft",
    "pre_open",
    "bidding",
    "closed",
    "allotted",
    "listed",
    "postponed",
    "withdrawn",
}
_IPO_PRICING_METHODS = {"book_built", "fixed_price"}
_IPO_OBJECT_CATEGORIES = {
    "capex",
    "debt_repayment",
    "working_capital",
    "acquisitions",
    "gcp",
    "other",
}
_COMMODITY_INSTRUMENTS = {"spot", "futures", "continuous_futures", "benchmark", "etf"}
_EQUITY_DATASETS = {"annuals", "peers", "ownership", "business_vs_price"}
_COMMODITY_DATASETS = {"balances", "contract_spec"}
_IPO_DATASETS = {
    "issue_terms",
    "objects_of_issue",
    "annuals",
    "ownership_transition",
    "lockin_schedule",
    "peers",
    "subscription",
    "anchor_book",
    "reservations",
}
_ALLOWED_DATASETS = _EQUITY_DATASETS | _COMMODITY_DATASETS | _IPO_DATASETS | {"market"}
_CHAPTER_IDS_BY_TYPE = {
    "equity": EQUITY_CHAPTER_IDS,
    "commodity": COMMODITY_CHAPTER_IDS,
    "ipo": IPO_CHAPTER_IDS,
}
_ALLOWED_BLOCK_TYPES = {"paragraph", "bullets", "table", "flow", "drivers", "timeline", "verdict"}


def looks_like_json_candidate(raw_text: str) -> bool:
    """Return True if raw_text appears to be JSON (so malformed JSON never falls back to Markdown)."""
    text = _unwrap_json_fence(raw_text)
    return text.startswith("{") or text.startswith("[")


def _unwrap_json_fence(raw_text: str) -> str:
    text = (raw_text or "").lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n").strip()
    if text.startswith(("{", "[")):
        return text
    if not text.startswith("# "):
        m = _JSON_FENCE_RE.search(text)
        if m:
            inner = m.group(1).strip()
            if inner.startswith(("{", "[")):
                return inner
    return text


def _strict_object_pairs_hook(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj: dict[str, Any] = {}
    for k, v in pairs:
        if k in obj:
            raise StoryImportError(f"Duplicate JSON key '{k}'. Remove the duplicate key.")
        obj[k] = v
    return obj


def _reject_constant(val: str) -> Any:
    raise StoryImportError(f"Invalid JSON numeric constant '{val}'. Use null or a finite number.")


def _parse_iso_date(val: Any, path: str) -> date:
    if not isinstance(val, str) or not _ISO_DATE_RE.match(val):
        raise StoryImportError(f"{path}: expected ISO date YYYY-MM-DD, got {val!r}.")
    try:
        return date.fromisoformat(val)
    except ValueError as exc:
        raise StoryImportError(f"{path}: invalid calendar date {val!r} ({exc}).") from exc


def _is_finite_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def _require_nonempty_str(val: Any, path: str) -> str:
    if not isinstance(val, str) or not val.strip():
        raise StoryImportError(f"{path}: expected a non-empty string.")
    return val.strip()


def _require_optional_str(val: Any, path: str) -> Optional[str]:
    if val is None:
        return None
    return _require_nonempty_str(val, path)


_MD_LINK_RE = re.compile(r"^\[[^\]]*\]\(([^)\s]+)\)$")


def _is_safe_http_url(url: Any) -> bool:
    if not isinstance(url, str):
        return False
    try:
        parsed = urlparse(url.strip())
        return parsed.scheme.lower() in {"http", "https"} and bool(parsed.netloc)
    except Exception:
        return False


def _normalize_source_url(url: Any) -> str | None:
    if not isinstance(url, str):
        return None
    cleaned = url.strip()
    m = _MD_LINK_RE.match(cleaned)
    if m:
        cleaned = m.group(1).strip()
    return cleaned if _is_safe_http_url(cleaned) else None


def _validate_refs(refs: Any, valid_ids: set[str], path: str, *, allow_empty: bool = True) -> list[str]:
    if not isinstance(refs, list):
        raise StoryImportError(f"{path}: expected an array of source IDs.")
    if not allow_empty and not refs:
        raise StoryImportError(f"{path}: must reference at least one source ID (e.g. [\"S1\"]).")
    out: list[str] = []
    for idx, ref in enumerate(refs):
        if not isinstance(ref, str) or ref not in valid_ids:
            raise StoryImportError(f"{path}[{idx}]: unknown source ID {ref!r}. Define it in sources first.")
        out.append(ref)
    return out


def parse_and_validate_v2(stock_name: str, raw_text: str) -> dict[str, Any]:
    """Parse strict JSON v2 and validate schema + semantic rules."""
    cleaned = _unwrap_json_fence(raw_text)
    if not cleaned:
        raise StoryImportError("Analysis input is empty. Paste a v2 JSON object or select a .json file.")

    try:
        doc = json.loads(
            cleaned,
            object_pairs_hook=_strict_object_pairs_hook,
            parse_constant=_reject_constant,
        )
    except json.JSONDecodeError as exc:
        raise StoryImportError(
            f"Malformed JSON at line {exc.lineno}, column {exc.colno}: {exc.msg}."
        ) from exc

    if not isinstance(doc, dict):
        raise StoryImportError("Root JSON value must be an object {...}.")

    extra_root = set(doc.keys()) - (_ROOT_REQUIRED | _ROOT_OPTIONAL)
    if extra_root:
        raise StoryImportError(f"Unexpected root field(s): {', '.join(sorted(extra_root))}.")
    missing_root = _ROOT_REQUIRED - set(doc.keys())
    if missing_root:
        raise StoryImportError(f"Missing required root field(s): {', '.join(sorted(missing_root))}.")

    # Asset & schema_version
    asset = doc["asset"]
    if not isinstance(asset, dict):
        raise StoryImportError("asset: must be an object.")

    asset_type = asset.get("type")
    if asset_type not in {"equity", "commodity", "ipo"}:
        raise StoryImportError("asset.type: must be 'equity', 'commodity', or 'ipo'.")

    schema_version = doc["schema_version"]
    if asset_type == "ipo" or schema_version == "ipo-v1":
        if schema_version != "ipo-v1":
            raise StoryImportError(
                f"schema_version: expected string 'ipo-v1' for ipo, got {schema_version!r}."
            )
        if asset_type != "ipo":
            raise StoryImportError(
                f"asset.type: must be 'ipo' when schema_version is 'ipo-v1', got {asset_type!r}."
            )
        extra_asset = set(asset.keys()) - (_IPO_ASSET_REQUIRED | _IPO_ASSET_OPTIONAL)
        if extra_asset:
            raise StoryImportError(f"asset: unexpected field(s): {', '.join(sorted(extra_asset))}.")
        missing_asset = _IPO_ASSET_REQUIRED - set(asset.keys())
        if missing_asset:
            raise StoryImportError(f"asset: missing required field(s): {', '.join(sorted(missing_asset))}.")
    else:
        if schema_version != 2 or isinstance(schema_version, bool):
            raise StoryImportError(
                f"schema_version: expected integer 2, got {schema_version!r}."
            )
        extra_asset = set(asset.keys()) - _ASSET_REQUIRED
        if extra_asset:
            raise StoryImportError(f"asset: unexpected field(s): {', '.join(sorted(extra_asset))}.")
        missing_asset = _ASSET_REQUIRED - set(asset.keys())
        if missing_asset:
            raise StoryImportError(f"asset: missing required field(s): {', '.join(sorted(missing_asset))}.")

    asset_name = _require_nonempty_str(asset["name"], "asset.name")
    if stock_name and normalize_stock_name(stock_name) != normalize_stock_name(asset_name):
        raise StoryImportError(
            f"asset.name ({asset_name!r}) does not match the entered name ({stock_name!r})."
        )

    instrument = asset["instrument"]
    if asset_type == "equity" and instrument != "equity":
        raise StoryImportError("asset.instrument: must be 'equity' when asset.type is 'equity'.")
    if asset_type == "ipo" and instrument != "equity":
        raise StoryImportError("asset.instrument: must be 'equity' when asset.type is 'ipo'.")
    if asset_type == "commodity" and instrument not in _COMMODITY_INSTRUMENTS:
        raise StoryImportError(
            f"asset.instrument: must be one of {sorted(_COMMODITY_INSTRUMENTS)} for commodity."
        )

    if asset_type == "ipo":
        board = _require_optional_str(asset["board"], "asset.board")
        if board is not None and board not in _IPO_BOARDS:
            raise StoryImportError(
                f"asset.board: must be 'mainboard', 'sme', or null, got {board!r}."
            )
        _require_optional_str(asset["icdr_route"], "asset.icdr_route")

    _require_optional_str(asset["venue"], "asset.venue")
    _require_optional_str(asset["symbol"], "asset.symbol")
    contract = _require_optional_str(asset.get("contract"), "asset.contract")
    if instrument in {"futures", "continuous_futures"} and not contract:
        raise StoryImportError(
            "asset.contract: required for 'futures' and 'continuous_futures' instruments."
        )
    if instrument not in {"futures", "continuous_futures"} and contract is not None:
        raise StoryImportError(
            "asset.contract: must be null when instrument is not futures or continuous_futures."
        )

    currency = _require_nonempty_str(asset["currency"], "asset.currency")
    if not _CURRENCY_RE.match(currency):
        raise StoryImportError("asset.currency: must be a 3-letter ISO currency code (e.g. INR, USD).")
    _require_nonempty_str(asset["quote_unit"], "asset.quote_unit")
    _require_nonempty_str(asset["category"], "asset.category")

    cutoff_date = _parse_iso_date(doc["research_as_of"], "research_as_of")
    _require_nonempty_str(doc["hook"], "hook")
    _require_optional_str(doc["financials_through"], "financials_through")
    _require_optional_str(doc["reporting_basis"], "reporting_basis")

    # Sources
    sources = doc["sources"]
    if not isinstance(sources, list) or not sources:
        raise StoryImportError("sources: must be a non-empty array of source objects.")
    valid_source_ids: set[str] = set()
    for idx, src in enumerate(sources):
        p = f"sources[{idx}]"
        if not isinstance(src, dict):
            raise StoryImportError(f"{p}: must be an object.")
        if set(src.keys()) != {"id", "title", "publisher", "url", "date"}:
            raise StoryImportError(f"{p}: must have exact keys id, title, publisher, url, date.")
        sid = _require_nonempty_str(src["id"], f"{p}.id")
        if not _SOURCE_ID_RE.match(sid):
            raise StoryImportError(f"{p}.id: must match S1, S2, ... (got {sid!r}).")
        if sid in valid_source_ids:
            raise StoryImportError(f"{p}.id: duplicate source ID {sid!r}.")
        valid_source_ids.add(sid)
        _require_nonempty_str(src["title"], f"{p}.title")
        _require_nonempty_str(src["publisher"], f"{p}.publisher")
        clean_url = _normalize_source_url(src["url"])
        if not clean_url:
            raise StoryImportError(f"{p}.url: must be a valid http(s) URL.")
        src["url"] = clean_url
        if src["date"] is not None:
            src_dt = _parse_iso_date(src["date"], f"{p}.date")
            if src_dt > cutoff_date:
                raise StoryImportError(
                    f"{p}.date ({src['date']}) cannot be later than research_as_of ({doc['research_as_of']})."
                )

    # KPIs
    kpis = doc["kpis"]
    if not isinstance(kpis, list):
        raise StoryImportError("kpis: must be an array.")
    for idx, kpi in enumerate(kpis):
        p = f"kpis[{idx}]"
        if not isinstance(kpi, dict):
            raise StoryImportError(f"{p}: must be an object.")
        if set(kpi.keys()) != {"label", "value", "context", "refs"}:
            raise StoryImportError(f"{p}: must have exact keys label, value, context, refs.")
        _require_nonempty_str(kpi["label"], f"{p}.label")
        _require_nonempty_str(kpi["value"], f"{p}.value")
        _require_nonempty_str(kpi["context"], f"{p}.context")
        _validate_refs(kpi["refs"], valid_source_ids, f"{p}.refs", allow_empty=False)

    # Chapters
    chapters = doc["chapters"]
    expected_ids = _CHAPTER_IDS_BY_TYPE[asset_type]
    if not isinstance(chapters, list) or len(chapters) != len(expected_ids):
        raise StoryImportError(
            f"chapters: expected exactly {len(expected_ids)} chapters for {asset_type} in order {expected_ids}."
        )
    for idx, ch in enumerate(chapters):
        p = f"chapters[{idx}]"
        if not isinstance(ch, dict):
            raise StoryImportError(f"{p}: must be an object.")
        required_ch = {"id", "short", "question", "answer", "refs", "blocks"}
        optional_ch = {"key_number", "lesson", "terms"}
        if not required_ch.issubset(ch.keys()):
            missing = required_ch - set(ch.keys())
            raise StoryImportError(f"{p}: missing required field(s): {', '.join(sorted(missing))}.")
        extra_ch = set(ch.keys()) - (required_ch | optional_ch)
        if extra_ch:
            raise StoryImportError(f"{p}: unexpected field(s): {', '.join(sorted(extra_ch))}.")
        if ch["id"] != expected_ids[idx]:
            raise StoryImportError(
                f"{p}.id: expected {expected_ids[idx]!r} at position {idx}, got {ch['id']!r}."
            )
        _require_nonempty_str(ch["short"], f"{p}.short")
        _require_nonempty_str(ch["question"], f"{p}.question")
        _require_nonempty_str(ch["answer"], f"{p}.answer")
        _validate_refs(ch["refs"], valid_source_ids, f"{p}.refs", allow_empty=True)
        if "key_number" in ch and ch["key_number"] is not None:
            kn = ch["key_number"]
            if not isinstance(kn, dict) or set(kn.keys()) != {"value", "label"}:
                raise StoryImportError(f"{p}.key_number: must have exact keys value, label.")
            _require_nonempty_str(kn["value"], f"{p}.key_number.value")
            _require_nonempty_str(kn["label"], f"{p}.key_number.label")
        if "lesson" in ch and ch["lesson"] is not None:
            _require_nonempty_str(ch["lesson"], f"{p}.lesson")
        if "terms" in ch and ch["terms"] is not None:
            if not isinstance(ch["terms"], list) or not all(isinstance(t, str) and t.strip() for t in ch["terms"]):
                raise StoryImportError(f"{p}.terms: must be an array of non-empty strings.")

        blocks = ch["blocks"]
        if not isinstance(blocks, list):
            raise StoryImportError(f"{p}.blocks: must be an array.")
        chapter_ids = frozenset(expected_ids)
        for b_idx, blk in enumerate(blocks):
            _validate_block(blk, valid_source_ids, f"{p}.blocks[{b_idx}]", chapter_ids=chapter_ids)

    # Tracking (v2.1 optional)
    if "tracking" in doc:
        _validate_tracking(doc["tracking"], asset)

    # Datasets
    datasets = doc["datasets"]
    if not isinstance(datasets, dict):
        raise StoryImportError("datasets: must be an object.")
    extra_ds = set(datasets.keys()) - _ALLOWED_DATASETS
    if extra_ds:
        raise StoryImportError(f"datasets: unexpected key(s): {', '.join(sorted(extra_ds))}.")
    if asset_type == "equity":
        bad = set(datasets.keys()) - (_EQUITY_DATASETS | {"market"})
        if bad:
            raise StoryImportError(f"datasets: non-equity dataset(s) {sorted(bad)} not allowed on equity.")
    elif asset_type == "commodity":
        bad = set(datasets.keys()) - (_COMMODITY_DATASETS | {"market"})
        if bad:
            raise StoryImportError(f"datasets: non-commodity dataset(s) {sorted(bad)} not allowed on commodity.")
    else:
        bad = set(datasets.keys()) - (_IPO_DATASETS | {"market"})
        if bad:
            raise StoryImportError(f"datasets: unsupported dataset(s) {sorted(bad)} on ipo.")
        if "issue_terms" not in datasets:
            raise StoryImportError("datasets.issue_terms: required for asset.type 'ipo'.")

    _validate_datasets(datasets, asset, cutoff_date, valid_source_ids)
    return doc


def _normalize_verdict_items(
    raw: Any,
    valid_source_ids: set[str],
    field_path: str,
) -> list[str]:
    """Accept clean arrays of strings plus safe LLM coercions (null, single str, or {text, refs})."""
    if raw is None:
        return []
    if isinstance(raw, str):
        cleaned = raw.strip()
        return [cleaned] if cleaned else []
    if not isinstance(raw, list):
        raise StoryImportError(f"{field_path}: must be an array of non-empty strings.")

    out: list[str] = []
    for idx, item in enumerate(raw):
        if isinstance(item, str):
            s = item.strip()
            if s:
                out.append(s)
        elif isinstance(item, dict):
            if "refs" in item and item["refs"] is not None:
                _validate_refs(item["refs"], valid_source_ids, f"{field_path}[{idx}].refs", allow_empty=True)
            txt = next(
                (item[k].strip() for k in ("text", "point", "summary", "reason", "item", "label") if isinstance(item.get(k), str) and item[k].strip()),
                None,
            )
            if not txt:
                raise StoryImportError(f"{field_path}: must be an array of non-empty strings.")
            out.append(txt)
        else:
            raise StoryImportError(f"{field_path}: must be an array of non-empty strings.")
    return out


def _validate_block(
    blk: Any,
    valid_source_ids: set[str],
    path: str,
    *,
    chapter_ids: frozenset[str] = frozenset(),
) -> None:
    if not isinstance(blk, dict):
        raise StoryImportError(f"{path}: block must be an object.")
    btype = blk.get("type")
    if btype not in _ALLOWED_BLOCK_TYPES:
        raise StoryImportError(f"{path}.type: unsupported block type {btype!r}.")
    if "refs" in blk:
        _validate_refs(blk["refs"], valid_source_ids, f"{path}.refs", allow_empty=True)

    if btype == "paragraph":
        _require_nonempty_str(blk.get("text"), f"{path}.text")
    elif btype == "bullets":
        items = blk.get("items")
        if not isinstance(items, list) or not items or not all(isinstance(i, str) and i.strip() for i in items):
            raise StoryImportError(f"{path}.items: must be a non-empty array of strings.")
    elif btype == "table":
        _require_nonempty_str(blk.get("caption"), f"{path}.caption")
        cols = blk.get("columns")
        rows = blk.get("rows")
        if not isinstance(cols, list) or not cols or not all(isinstance(c, str) and c.strip() for c in cols):
            raise StoryImportError(f"{path}.columns: must be a non-empty array of strings.")
        if not isinstance(rows, list):
            raise StoryImportError(f"{path}.rows: must be an array.")
        for r_idx, row in enumerate(rows):
            if not isinstance(row, list) or len(row) != len(cols):
                raise StoryImportError(f"{path}.rows[{r_idx}]: expected {len(cols)} cells to match columns.")
            for c_idx, cell in enumerate(row):
                if cell is not None and not isinstance(cell, str) and not _is_finite_number(cell):
                    raise StoryImportError(f"{path}.rows[{r_idx}][{c_idx}]: cell must be string, finite number, or null.")
    elif btype == "flow":
        steps = blk.get("steps")
        if not isinstance(steps, list) or not steps:
            raise StoryImportError(f"{path}.steps: must be a non-empty array.")
        for s_idx, step in enumerate(steps):
            if not isinstance(step, dict) or set(step.keys()) != {"label", "text"}:
                raise StoryImportError(f"{path}.steps[{s_idx}]: must have exact keys label, text.")
            _require_nonempty_str(step["label"], f"{path}.steps[{s_idx}].label")
            _require_nonempty_str(step["text"], f"{path}.steps[{s_idx}].text")
    elif btype == "drivers":
        rows = blk.get("rows")
        if not isinstance(rows, list) or not rows:
            raise StoryImportError(f"{path}.rows: must be a non-empty array.")
        for r_idx, row in enumerate(rows):
            if not isinstance(row, dict) or set(row.keys()) != {"driver", "reading", "mechanism", "effect"}:
                raise StoryImportError(f"{path}.rows[{r_idx}]: must have exact keys driver, reading, mechanism, effect.")
            for k in ("driver", "reading", "mechanism", "effect"):
                _require_nonempty_str(row[k], f"{path}.rows[{r_idx}].{k}")
    elif btype == "timeline":
        events = blk.get("events")
        if not isinstance(events, list) or not events:
            raise StoryImportError(f"{path}.events: must be a non-empty array.")
        for e_idx, ev in enumerate(events):
            ep = f"{path}.events[{e_idx}]"
            if not isinstance(ev, dict) or not {"when", "date", "title", "text", "refs"}.issubset(ev.keys()):
                raise StoryImportError(f"{ep}: must have keys when, date, title, text, refs.")
            _require_nonempty_str(ev["when"], f"{ep}.when")
            if ev["date"] is not None:
                _parse_iso_date(ev["date"], f"{ep}.date")
            _require_nonempty_str(ev["title"], f"{ep}.title")
            _require_nonempty_str(ev["text"], f"{ep}.text")
            _validate_refs(ev["refs"], valid_source_ids, f"{ep}.refs", allow_empty=False)
            if ev.get("label") is not None:
                lbl = _require_nonempty_str(ev["label"], f"{ep}.label")
                if len(lbl) > _EVENT_LABEL_MAX:
                    raise StoryImportError(
                        f"{ep}.label: use at most {_EVENT_LABEL_MAX} characters (got {len(lbl)})."
                    )
            if ev.get("affects") is not None:
                aff = ev["affects"]
                if not isinstance(aff, list) or not all(isinstance(a, str) for a in aff) or len(set(aff)) != len(aff):
                    raise StoryImportError(f"{ep}.affects: must be an array of unique chapter IDs.")
                unknown = [a for a in aff if chapter_ids and a not in chapter_ids]
                if unknown:
                    raise StoryImportError(
                        f"{ep}.affects: unknown chapter ID(s) {unknown}. Use IDs from {sorted(chapter_ids)}."
                    )
    elif btype == "verdict":
        for k in ("optimism", "caution", "watch"):
            blk[k] = _normalize_verdict_items(blk.get(k), valid_source_ids, f"{path}.{k}")
        if blk.get("scenarios") is None:
            blk["scenarios"] = []
        scenarios = blk.get("scenarios")
        if not isinstance(scenarios, list):
            raise StoryImportError(f"{path}.scenarios: must be an array.")
        seen_cases: set[str] = set()
        for s_idx, sc in enumerate(scenarios):
            sp = f"{path}.scenarios[{s_idx}]"
            if not isinstance(sc, dict) or not {"case", "text"} <= sc.keys() or (set(sc.keys()) - {"case", "text", "name"}):
                raise StoryImportError(f"{sp}: must have keys case and text, and may have name.")
            if sc["case"] not in {"base", "bull", "bear"}:
                raise StoryImportError(f"{sp}.case: must be 'base', 'bull', or 'bear'.")
            if sc["case"] in seen_cases:
                raise StoryImportError(f"{sp}.case: duplicate scenario case {sc['case']!r}.")
            seen_cases.add(sc["case"])
            _require_nonempty_str(sc["text"], f"{sp}.text")
            if "name" in sc:
                sc_name = _require_nonempty_str(sc["name"], f"{sp}.name")
                if len(sc_name) > _SCENARIO_NAME_MAX:
                    raise StoryImportError(f"{sp}.name: use at most {_SCENARIO_NAME_MAX} characters.")


def _validate_news_keywords(kws: Any) -> None:
    if not isinstance(kws, list) or not (1 <= len(kws) <= 6):
        raise StoryImportError("tracking.news_keywords: must be an array of 1 to 6 phrases.")
    seen: set[str] = set()
    for idx, kw in enumerate(kws):
        kp = f"tracking.news_keywords[{idx}]"
        s = _require_nonempty_str(kw, kp)
        if not (2 <= len(s) <= _KEYWORD_MAX):
            raise StoryImportError(f"{kp}: length must be 2–{_KEYWORD_MAX} characters.")
        low = s.lower()
        if low in seen:
            raise StoryImportError(f"{kp}: duplicate phrase {s!r} (case-insensitive).")
        seen.add(low)


def _validate_tracking(tracking: Any, asset: dict[str, Any]) -> None:
    if not isinstance(tracking, dict) or set(tracking.keys()) != {"price_feed", "news_keywords"}:
        raise StoryImportError("tracking: must have exact keys price_feed, news_keywords.")
    _validate_news_keywords(tracking["news_keywords"])
    feed = tracking["price_feed"]
    if feed is None:
        return
    keys = {"symbol", "label", "unit", "is_proxy", "proxy_note"}
    if not isinstance(feed, dict) or set(feed.keys()) != keys:
        raise StoryImportError(
            "tracking.price_feed: must be null or have exact keys " + ", ".join(sorted(keys)) + "."
        )
    symbol = _require_nonempty_str(feed["symbol"], "tracking.price_feed.symbol")
    if not FEED_SYMBOL_RE.match(symbol):
        raise StoryImportError(
            "tracking.price_feed.symbol: use an upper-case NSE (.NS) or BSE (.BO) Yahoo symbol, e.g. BLSPOLY.NS or SILVERBEES.NS."
        )
    label = _require_nonempty_str(feed["label"], "tracking.price_feed.label")
    if len(label) > _FEED_LABEL_MAX:
        raise StoryImportError(f"tracking.price_feed.label: use at most {_FEED_LABEL_MAX} characters.")
    unit = _require_nonempty_str(feed["unit"], "tracking.price_feed.unit")
    if len(unit) > _FEED_UNIT_MAX:
        raise StoryImportError(f"tracking.price_feed.unit: use at most {_FEED_UNIT_MAX} characters.")
    if not isinstance(feed["is_proxy"], bool):
        raise StoryImportError("tracking.price_feed.is_proxy: must be a boolean.")
    if feed["is_proxy"]:
        note = _require_nonempty_str(feed["proxy_note"], "tracking.price_feed.proxy_note")
        if len(note) > _PROXY_NOTE_MAX:
            raise StoryImportError(f"tracking.price_feed.proxy_note: use at most {_PROXY_NOTE_MAX} characters.")
    elif feed["proxy_note"] is not None:
        raise StoryImportError("tracking.price_feed.proxy_note: must be null when is_proxy is false.")

    base, suffix = symbol.rsplit(".", 1)
    own = (asset.get("symbol") or "").strip().upper()
    if asset["type"] in {"equity", "ipo"}:
        if feed["is_proxy"]:
            raise StoryImportError(
                f"tracking.price_feed.is_proxy: must be false for {asset['type']}."
            )
        if asset["currency"] != "INR":
            raise StoryImportError(
                f"tracking.price_feed: {asset['type']} feeds are only supported for INR assets."
            )
        if not own or base != own:
            raise StoryImportError(
                f"tracking.price_feed.symbol: {asset['type']} feed base ({base}) must match asset.symbol ({own or 'missing'})."
            )
        venue = (asset.get("venue") or "").strip().upper()
        expected_suffix = _VENUE_SUFFIX.get(venue)
        if expected_suffix and suffix != expected_suffix:
            raise StoryImportError(
                f"tracking.price_feed.symbol: expected .{expected_suffix} for venue {venue}."
            )
    else:
        is_self_etf = asset["instrument"] == "etf" and base == own
        if feed["is_proxy"] == is_self_etf:
            raise StoryImportError(
                "tracking.price_feed.is_proxy: must be false only when the feed is the ETF itself; "
                "set true with a proxy_note for any other listed stand-in."
            )


def _validate_datasets(
    datasets: dict[str, Any],
    asset: dict[str, Any],
    cutoff_date: date,
    valid_source_ids: set[str],
) -> None:
    if "annuals" in datasets:
        ds = datasets["annuals"]
        _validate_table_dataset(ds, {"year", "sales", "operating_profit", "net_profit", "operating_cash_flow"}, valid_source_ids, "datasets.annuals")
        for idx, row in enumerate(ds["rows"]):
            if not isinstance(row["year"], str) or not _FY_RE.match(row["year"]):
                raise StoryImportError(f"datasets.annuals.rows[{idx}].year: expected FY2025 format.")
            for k in ("sales", "operating_profit", "net_profit", "operating_cash_flow"):
                if row[k] is not None and not _is_finite_number(row[k]):
                    raise StoryImportError(f"datasets.annuals.rows[{idx}].{k}: must be finite number or null.")

    if "peers" in datasets:
        ds = datasets["peers"]
        peer_keys = {"role", "name", "symbol", "pe", "pb", "sales_growth_pct", "op_margin_pct"}
        peer_num_keys: tuple[str, ...] = ("pe", "pb", "sales_growth_pct", "op_margin_pct")
        optional_peer_keys: set[str] | None = None
        if asset["type"] == "ipo":
            peer_keys = peer_keys | {"roce_pct"}
            optional_peer_keys = {"ev_ebitda", "debt_to_equity"}
            peer_num_keys = peer_num_keys + ("roce_pct",)
        _validate_table_dataset(ds, peer_keys, valid_source_ids, "datasets.peers", optional_row_keys=optional_peer_keys)
        subjects = 0
        for idx, row in enumerate(ds["rows"]):
            if row["role"] not in {"subject", "peer"}:
                raise StoryImportError(f"datasets.peers.rows[{idx}].role: must be 'subject' or 'peer'.")
            if row["role"] == "subject":
                subjects += 1
            _require_nonempty_str(row["name"], f"datasets.peers.rows[{idx}].name")
            _require_optional_str(row["symbol"], f"datasets.peers.rows[{idx}].symbol")
            check_num_keys = peer_num_keys + tuple(k for k in ("ev_ebitda", "debt_to_equity") if k in row)
            for k in check_num_keys:
                if row[k] is not None and not _is_finite_number(row[k]):
                    raise StoryImportError(f"datasets.peers.rows[{idx}].{k}: must be finite number or null.")
        if subjects != 1:
            raise StoryImportError(f"datasets.peers.rows: expected exactly 1 row with role 'subject', found {subjects}.")

    if "issue_terms" in datasets:
        _validate_issue_terms(datasets["issue_terms"], valid_source_ids)

    if "objects_of_issue" in datasets:
        ds = datasets["objects_of_issue"]
        _validate_table_dataset(ds, {"object", "amount_cr", "pct_of_net_fresh", "category"}, valid_source_ids, "datasets.objects_of_issue")
        for idx, row in enumerate(ds["rows"]):
            rp = f"datasets.objects_of_issue.rows[{idx}]"
            _require_nonempty_str(row["object"], f"{rp}.object")
            if row["amount_cr"] is not None and (not _is_finite_number(row["amount_cr"]) or row["amount_cr"] < 0):
                raise StoryImportError(f"{rp}.amount_cr: must be a non-negative finite number or null.")
            if row["pct_of_net_fresh"] is not None and (not _is_finite_number(row["pct_of_net_fresh"]) or row["pct_of_net_fresh"] < 0 or row["pct_of_net_fresh"] > 100):
                raise StoryImportError(f"{rp}.pct_of_net_fresh: must be 0-100 or null.")
            if row["category"] not in _IPO_OBJECT_CATEGORIES:
                raise StoryImportError(
                    f"{rp}.category: must be one of {sorted(_IPO_OBJECT_CATEGORIES)}, got {row['category']!r}."
                )

    if "ownership_transition" in datasets:
        ds = datasets["ownership_transition"]
        _validate_table_dataset(ds, {"holder_group", "pre_issue_pct", "ofs_cr", "post_issue_pct", "waca_per_share"}, valid_source_ids, "datasets.ownership_transition")
        for idx, row in enumerate(ds["rows"]):
            rp = f"datasets.ownership_transition.rows[{idx}]"
            _require_nonempty_str(row["holder_group"], f"{rp}.holder_group")
            for k in ("pre_issue_pct", "post_issue_pct"):
                v = row[k]
                if v is not None and (not _is_finite_number(v) or v < 0 or v > 100):
                    raise StoryImportError(f"{rp}.{k}: must be 0-100 or null.")
            for k in ("ofs_cr", "waca_per_share"):
                v = row[k]
                if v is not None and (not _is_finite_number(v) or v < 0):
                    raise StoryImportError(f"{rp}.{k}: must be a non-negative finite number or null.")

    if "lockin_schedule" in datasets:
        ds = datasets["lockin_schedule"]
        _validate_table_dataset(ds, {"category", "shares_or_pct", "lockin_period", "unlock_note"}, valid_source_ids, "datasets.lockin_schedule")
        for idx, row in enumerate(ds["rows"]):
            rp = f"datasets.lockin_schedule.rows[{idx}]"
            _require_nonempty_str(row["category"], f"{rp}.category")
            _require_nonempty_str(row["shares_or_pct"], f"{rp}.shares_or_pct")
            _require_nonempty_str(row["lockin_period"], f"{rp}.lockin_period")
            _require_optional_str(row["unlock_note"], f"{rp}.unlock_note")

    if "subscription" in datasets:
        _validate_ipo_subscription(datasets["subscription"], cutoff_date, valid_source_ids)

    if "anchor_book" in datasets:
        _validate_anchor_book(datasets["anchor_book"], cutoff_date, valid_source_ids)

    if "reservations" in datasets:
        _validate_ipo_reservations(datasets["reservations"], valid_source_ids)

    if "ownership" in datasets:
        ds = datasets["ownership"]
        _validate_table_dataset(ds, {"quarter_end", "promoter_pct", "fii_pct", "dii_pct", "retail_pct"}, valid_source_ids, "datasets.ownership")
        prev_q: Optional[date] = None
        for idx, row in enumerate(ds["rows"]):
            qd = _parse_iso_date(row["quarter_end"], f"datasets.ownership.rows[{idx}].quarter_end")
            if prev_q is not None and qd <= prev_q:
                raise StoryImportError(f"datasets.ownership.rows[{idx}].quarter_end: dates must be strictly increasing.")
            prev_q = qd
            for k in ("promoter_pct", "fii_pct", "dii_pct", "retail_pct"):
                v = row[k]
                if v is not None and (not _is_finite_number(v) or v < 0 or v > 100):
                    raise StoryImportError(f"datasets.ownership.rows[{idx}].{k}: must be 0-100 or null.")

    if "business_vs_price" in datasets:
        ds = datasets["business_vs_price"]
        _validate_table_dataset(ds, {"horizon", "financial_from", "financial_to", "price_from", "price_to", "sales_pct", "profit_pct", "price_pct"}, valid_source_ids, "datasets.business_vs_price")
        for idx, row in enumerate(ds["rows"]):
            if row["horizon"] not in {"1Y", "3Y", "5Y", "10Y"}:
                raise StoryImportError(f"datasets.business_vs_price.rows[{idx}].horizon: must be 1Y, 3Y, 5Y, or 10Y.")
            for k in ("financial_from", "financial_to", "price_from", "price_to"):
                _require_optional_str(row[k], f"datasets.business_vs_price.rows[{idx}].{k}")
            for k in ("sales_pct", "profit_pct", "price_pct"):
                if row[k] is not None and not _is_finite_number(row[k]):
                    raise StoryImportError(f"datasets.business_vs_price.rows[{idx}].{k}: must be finite number or null.")

    if "balances" in datasets:
        ds = datasets["balances"]
        _validate_table_dataset(ds, {"period", "geography", "group", "measure", "value", "unit"}, valid_source_ids, "datasets.balances")
        for idx, row in enumerate(ds["rows"]):
            for k in ("period", "geography", "group", "measure", "unit"):
                _require_nonempty_str(row[k], f"datasets.balances.rows[{idx}].{k}")
            if row["value"] is not None and not _is_finite_number(row["value"]):
                raise StoryImportError(f"datasets.balances.rows[{idx}].value: must be finite number or null.")

    if "contract_spec" in datasets:
        if asset["instrument"] not in {"futures", "continuous_futures"}:
            raise StoryImportError("datasets.contract_spec: only allowed for futures or continuous_futures.")
        cs = datasets["contract_spec"]
        if not isinstance(cs, dict) or set(cs.keys()) != {"quote_quantity", "lot_quantity", "physical_unit", "currency", "effective_date", "refs"}:
            raise StoryImportError("datasets.contract_spec: must have exact keys quote_quantity, lot_quantity, physical_unit, currency, effective_date, refs.")
        if not _is_finite_number(cs["quote_quantity"]) or cs["quote_quantity"] <= 0:
            raise StoryImportError("datasets.contract_spec.quote_quantity: must be a positive number.")
        if not _is_finite_number(cs["lot_quantity"]) or cs["lot_quantity"] <= 0:
            raise StoryImportError("datasets.contract_spec.lot_quantity: must be a positive number.")
        _require_nonempty_str(cs["physical_unit"], "datasets.contract_spec.physical_unit")
        if cs["currency"] != asset["currency"]:
            raise StoryImportError("datasets.contract_spec.currency: must match asset.currency.")
        _parse_iso_date(cs["effective_date"], "datasets.contract_spec.effective_date")
        _validate_refs(cs["refs"], valid_source_ids, "datasets.contract_spec.refs", allow_empty=False)

    if "market" in datasets:
        mkt = datasets["market"]
        req = {
            "label", "venue", "symbol", "instrument", "contract", "currency",
            "quote_unit", "observation", "frequency", "adjustment", "is_proxy",
            "proxy_note", "refs", "points",
        }
        if not isinstance(mkt, dict) or set(mkt.keys()) != req:
            raise StoryImportError("datasets.market: missing or unexpected keys.")
        _require_nonempty_str(mkt["label"], "datasets.market.label")
        _require_optional_str(mkt["venue"], "datasets.market.venue")
        _require_optional_str(mkt["symbol"], "datasets.market.symbol")
        if mkt["instrument"] not in ({"equity"} | _COMMODITY_INSTRUMENTS):
            raise StoryImportError("datasets.market.instrument: invalid instrument.")
        _require_optional_str(mkt["contract"], "datasets.market.contract")
        _require_nonempty_str(mkt["currency"], "datasets.market.currency")
        _require_nonempty_str(mkt["quote_unit"], "datasets.market.quote_unit")
        if mkt["observation"] not in {"close", "settlement", "fixing"}:
            raise StoryImportError("datasets.market.observation: must be close, settlement, or fixing.")
        if mkt["frequency"] not in {"daily", "weekly", "monthly"}:
            raise StoryImportError("datasets.market.frequency: must be daily, weekly, or monthly.")
        _require_nonempty_str(mkt["adjustment"], "datasets.market.adjustment")
        if not isinstance(mkt["is_proxy"], bool):
            raise StoryImportError("datasets.market.is_proxy: must be boolean.")
        if mkt["is_proxy"] and not _require_optional_str(mkt["proxy_note"], "datasets.market.proxy_note"):
            raise StoryImportError("datasets.market.proxy_note: required when is_proxy is true.")
        if not mkt["is_proxy"] and mkt["proxy_note"] is not None:
            raise StoryImportError("datasets.market.proxy_note: must be null when is_proxy is false.")
        _validate_refs(mkt["refs"], valid_source_ids, "datasets.market.refs", allow_empty=False)

        points = mkt["points"]
        if not isinstance(points, list) or not points:
            raise StoryImportError("datasets.market.points: must be a non-empty array.")
        prev_dt: Optional[date] = None
        for idx, pt in enumerate(points):
            pp = f"datasets.market.points[{idx}]"
            if not isinstance(pt, dict):
                raise StoryImportError(f"{pp}: must be an object.")
            dt = _parse_iso_date(pt.get("date"), f"{pp}.date")
            if dt > cutoff_date:
                raise StoryImportError(f"{pp}.date: {dt.isoformat()} exceeds research_as_of ({cutoff_date.isoformat()}).")
            if prev_dt is not None and dt <= prev_dt:
                raise StoryImportError(f"{pp}.date: dates must be strictly increasing without duplicates.")
            prev_dt = dt
            close = pt.get("close")
            if not _is_finite_number(close):
                raise StoryImportError(f"{pp}.close: must be a finite number.")
            ohl_keys = [k for k in ("open", "high", "low") if k in pt and pt[k] is not None]
            if ohl_keys and len(ohl_keys) != 3:
                raise StoryImportError(f"{pp}: open, high, and low must all be provided together.")
            if len(ohl_keys) == 3:
                o, h, l = pt["open"], pt["high"], pt["low"]
                if not (_is_finite_number(o) and _is_finite_number(h) and _is_finite_number(l)):
                    raise StoryImportError(f"{pp}: open, high, low must be finite numbers.")
                if l > h or l > min(o, close) or h < max(o, close):
                    raise StoryImportError(f"{pp}: inconsistent OHLC bounds (low <= min(open, close) and high >= max(open, close)).")
            if "volume" in pt and pt["volume"] is not None:
                if not _is_finite_number(pt["volume"]) or pt["volume"] < 0:
                    raise StoryImportError(f"{pp}.volume: must be a non-negative finite number.")


def _validate_issue_terms(it: Any, valid_source_ids: set[str]) -> None:
    expected = {
        "basis",
        "refs",
        "offer_stage",
        "pricing_method",
        "price_band_low",
        "price_band_high",
        "fixed_offer_price",
        "final_offer_price",
        "face_value",
        "lot_size",
        "fresh_issue_cr",
        "ofs_cr",
        "total_issue_cr",
        "pre_issue_shares_cr",
        "post_issue_shares_cr",
        "open_date",
        "close_date",
        "allotment_date",
        "listing_date",
    }
    optional = {
        "qib_pct",
        "nii_pct",
        "retail_pct",
        "retail_discount_rs",
        "employee_discount_rs",
        "registrar",
    }
    if not isinstance(it, dict) or not expected.issubset(it.keys()) or not set(it.keys()).issubset(expected | optional):
        raise StoryImportError(
            "datasets.issue_terms: must include keys " + ", ".join(sorted(expected)) + "."
        )
    _require_nonempty_str(it["basis"], "datasets.issue_terms.basis")
    _validate_refs(it["refs"], valid_source_ids, "datasets.issue_terms.refs", allow_empty=False)
    if it["offer_stage"] not in _IPO_OFFER_STAGES:
        raise StoryImportError(
            f"datasets.issue_terms.offer_stage: must be one of {sorted(_IPO_OFFER_STAGES)}, got {it['offer_stage']!r}."
        )
    if it["pricing_method"] is not None and it["pricing_method"] not in _IPO_PRICING_METHODS:
        raise StoryImportError(
            f"datasets.issue_terms.pricing_method: must be 'book_built', 'fixed_price', or null, got {it['pricing_method']!r}."
        )
    for k in (
        "price_band_low",
        "price_band_high",
        "fixed_offer_price",
        "final_offer_price",
        "face_value",
        "pre_issue_shares_cr",
        "post_issue_shares_cr",
    ):
        v = it[k]
        if v is not None and (not _is_finite_number(v) or v <= 0):
            raise StoryImportError(f"datasets.issue_terms.{k}: must be a positive finite number or null.")
    if (
        it["price_band_low"] is not None
        and it["price_band_high"] is not None
        and it["price_band_low"] > it["price_band_high"]
    ):
        raise StoryImportError("datasets.issue_terms: price_band_low cannot exceed price_band_high.")
    if it["lot_size"] is not None:
        ls = it["lot_size"]
        if not _is_finite_number(ls) or ls <= 0 or not float(ls).is_integer():
            raise StoryImportError("datasets.issue_terms.lot_size: must be a positive integer or null.")
    for k in ("fresh_issue_cr", "ofs_cr", "total_issue_cr", "retail_discount_rs", "employee_discount_rs"):
        if k not in it:
            continue
        v = it[k]
        if v is not None and (not _is_finite_number(v) or v < 0):
            raise StoryImportError(f"datasets.issue_terms.{k}: must be a non-negative finite number or null.")
    for k in ("qib_pct", "nii_pct", "retail_pct"):
        if k not in it:
            continue
        v = it[k]
        if v is not None and (not _is_finite_number(v) or v < 0 or v > 100):
            raise StoryImportError(f"datasets.issue_terms.{k}: must be 0-100 or null.")
    if "registrar" in it:
        _require_optional_str(it["registrar"], "datasets.issue_terms.registrar")
    dates: dict[str, date] = {}
    for dk in ("open_date", "close_date", "allotment_date", "listing_date"):
        if it[dk] is not None:
            dates[dk] = _parse_iso_date(it[dk], f"datasets.issue_terms.{dk}")
    if "open_date" in dates and "close_date" in dates and dates["open_date"] > dates["close_date"]:
        raise StoryImportError("datasets.issue_terms: open_date cannot be later than close_date.")


def _validate_ipo_subscription(ds: Any, cutoff_date: date, valid_source_ids: set[str]) -> None:
    path = "datasets.subscription"
    required = {"basis", "refs", "rows"}
    allowed = required | {"as_of"}
    if not isinstance(ds, dict) or not required.issubset(ds.keys()) or not set(ds.keys()).issubset(allowed):
        raise StoryImportError(f"{path}: must have keys basis, refs, rows (and optional as_of).")
    _require_nonempty_str(ds["basis"], f"{path}.basis")
    _validate_refs(ds["refs"], valid_source_ids, f"{path}.refs", allow_empty=False)
    if ds.get("as_of") is not None:
        sub_dt = _parse_iso_date(ds["as_of"], f"{path}.as_of")
        if sub_dt > cutoff_date:
            raise StoryImportError(
                f"{path}.as_of ({ds['as_of']}) cannot be later than research_as_of ({cutoff_date.isoformat()})."
            )
    rows = ds["rows"]
    if not isinstance(rows, list) or not rows:
        raise StoryImportError(f"{path}.rows: expected a non-empty array of rows.")
    row_keys = {"category", "subscribers_count", "subscription_times", "shares_offered", "shares_bid"}
    for idx, row in enumerate(rows):
        rp = f"{path}.rows[{idx}]"
        if not isinstance(row, dict) or set(row.keys()) != row_keys:
            raise StoryImportError(f"{rp}: must have exact keys {', '.join(sorted(row_keys))}.")
        _require_nonempty_str(row["category"], f"{rp}.category")
        sub_cnt = row["subscribers_count"]
        if sub_cnt is not None and (not isinstance(sub_cnt, int) or isinstance(sub_cnt, bool) or sub_cnt < 0):
            raise StoryImportError(f"{rp}.subscribers_count: must be a non-negative integer or null.")
        for k in ("subscription_times", "shares_offered", "shares_bid"):
            val = row[k]
            if val is not None and (not _is_finite_number(val) or val < 0):
                raise StoryImportError(f"{rp}.{k}: must be a non-negative finite number or null.")


def _validate_anchor_book(ds: Any, cutoff_date: date, valid_source_ids: set[str]) -> None:
    path = "datasets.anchor_book"
    required = {"basis", "refs", "rows"}
    optional = {"as_of", "qib_anchor_pct", "anchor_amount_cr", "anchor_price", "top5_share_pct", "domestic_mf_pct"}
    if not isinstance(ds, dict) or not required.issubset(ds.keys()) or not set(ds.keys()).issubset(required | optional):
        raise StoryImportError(f"{path}: must have keys basis, refs, rows (and supported optional summary fields).")
    _require_nonempty_str(ds["basis"], f"{path}.basis")
    _validate_refs(ds["refs"], valid_source_ids, f"{path}.refs", allow_empty=False)
    if ds.get("as_of") is not None:
        anchor_dt = _parse_iso_date(ds["as_of"], f"{path}.as_of")
        if anchor_dt > cutoff_date:
            raise StoryImportError(
                f"{path}.as_of ({ds['as_of']}) cannot be later than research_as_of ({cutoff_date.isoformat()})."
            )
    for pct_k in ("qib_anchor_pct", "top5_share_pct", "domestic_mf_pct"):
        if pct_k in ds and ds[pct_k] is not None and (not _is_finite_number(ds[pct_k]) or ds[pct_k] < 0 or ds[pct_k] > 100):
            raise StoryImportError(f"{path}.{pct_k}: must be 0-100 or null.")
    for num_k in ("anchor_amount_cr", "anchor_price"):
        if num_k in ds and ds[num_k] is not None and (not _is_finite_number(ds[num_k]) or ds[num_k] < 0):
            raise StoryImportError(f"{path}.{num_k}: must be a non-negative finite number or null.")
    rows = ds["rows"]
    if not isinstance(rows, list) or not rows:
        raise StoryImportError(f"{path}.rows: expected a non-empty array of rows.")
    row_keys = {"investor", "category", "allocation_cr", "pct_of_anchor"}
    for idx, row in enumerate(rows):
        rp = f"{path}.rows[{idx}]"
        if not isinstance(row, dict) or set(row.keys()) != row_keys:
            raise StoryImportError(f"{rp}: must have exact keys {', '.join(sorted(row_keys))}.")
        _require_nonempty_str(row["investor"], f"{rp}.investor")
        _require_nonempty_str(row["category"], f"{rp}.category")
        if row["allocation_cr"] is not None and (not _is_finite_number(row["allocation_cr"]) or row["allocation_cr"] < 0):
            raise StoryImportError(f"{rp}.allocation_cr: must be a non-negative finite number or null.")
        if row["pct_of_anchor"] is not None and (not _is_finite_number(row["pct_of_anchor"]) or row["pct_of_anchor"] < 0 or row["pct_of_anchor"] > 100):
            raise StoryImportError(f"{rp}.pct_of_anchor: must be 0-100 or null.")


def _validate_ipo_reservations(ds: Any, valid_source_ids: set[str]) -> None:
    path = "datasets.reservations"
    row_keys = {"category", "quota_pct", "min_lots", "min_shares", "min_amount_rs", "max_amount_rs", "note"}
    _validate_table_dataset(ds, row_keys, valid_source_ids, path)
    for idx, row in enumerate(ds["rows"]):
        rp = f"{path}.rows[{idx}]"
        _require_nonempty_str(row["category"], f"{rp}.category")
        qp = row["quota_pct"]
        if qp is not None and (not _is_finite_number(qp) or qp < 0 or qp > 100):
            raise StoryImportError(f"{rp}.quota_pct: must be 0-100 or null.")
        for ik in ("min_lots", "min_shares"):
            iv = row[ik]
            if iv is not None and (not isinstance(iv, int) or isinstance(iv, bool) or iv < 0):
                raise StoryImportError(f"{rp}.{ik}: must be a non-negative integer or null.")
        for ak in ("min_amount_rs", "max_amount_rs"):
            av = row[ak]
            if av is not None and (not _is_finite_number(av) or av < 0):
                raise StoryImportError(f"{rp}.{ak}: must be a non-negative finite number or null.")
        _require_optional_str(row["note"], f"{rp}.note")


def _validate_table_dataset(
    ds: Any,
    row_keys: set[str],
    valid_source_ids: set[str],
    path: str,
    *,
    optional_row_keys: Optional[set[str]] = None,
) -> None:
    if not isinstance(ds, dict) or set(ds.keys()) != {"basis", "refs", "rows"}:
        raise StoryImportError(f"{path}: must have exact keys basis, refs, rows.")
    _require_nonempty_str(ds["basis"], f"{path}.basis")
    _validate_refs(ds["refs"], valid_source_ids, f"{path}.refs", allow_empty=False)
    rows = ds["rows"]
    if not isinstance(rows, list) or not rows:
        raise StoryImportError(f"{path}.rows: must be a non-empty array.")
    allowed = row_keys | (optional_row_keys or set())
    for idx, row in enumerate(rows):
        if not isinstance(row, dict) or not row_keys.issubset(row.keys()) or not set(row.keys()).issubset(allowed):
            raise StoryImportError(f"{path}.rows[{idx}]: must include keys {sorted(row_keys)}.")


def normalize_v2_story(doc: dict[str, Any], stock_name: Optional[str] = None) -> dict[str, Any]:
    """Normalize a validated v2 JSON document into the portal's internal story payload."""
    asset = doc["asset"]
    display_name = (stock_name or asset["name"]).strip()
    asset_type = asset["type"]
    instrument = asset["instrument"]
    venue = asset.get("venue") or ""
    symbol = asset.get("symbol") or ""
    listing = f"{venue}: {symbol}".strip(": ") if (venue or symbol) else asset["category"]
    contract = asset.get("contract") or ""
    identity_key = make_identity_key(asset_type, display_name, instrument, listing, contract)
    asset_id = make_asset_id(display_name, identity_key)

    act_map = CHAPTER_ACT_MAP[asset_type]
    chapters = []
    for idx, ch in enumerate(doc["chapters"], start=1):
        chapters.append({
            "id": ch["id"],
            "number": idx,
            "act": act_map[ch["id"]],
            "short": ch["short"],
            "question": ch["question"],
            "answer": ch["answer"],
            "refs": list(ch["refs"]),
            "blocks": list(ch["blocks"]),
            "key_figure": (
                {"value": ch["key_number"]["value"], "note": ch["key_number"]["label"]}
                if ch.get("key_number")
                else None
            ),
            "lesson": ch.get("lesson"),
            "terms": list(ch.get("terms") or []),
            "kind": "outlook" if ch["id"] == "outlook" else None,
        })

    sources = [
        {
            "id": s["id"],
            "label": f"{s['title']} ({s['publisher']})" + (f" · {s['date']}" if s.get("date") else ""),
            "title": s["title"],
            "publisher": s["publisher"],
            "url": s["url"],
            "date": s.get("date"),
        }
        for s in doc["sources"]
    ]

    kpis = [
        {
            "label": k["label"],
            "value": k["value"],
            "note": k["context"],
            "refs": list(k["refs"]),
        }
        for k in doc["kpis"]
    ]

    return {
        "format": "v2",
        "schema_version": doc["schema_version"],
        "asset_id": asset_id,
        "identity_key": identity_key,
        "stock_name": display_name,
        "asset_type": asset_type,
        "instrument": instrument,
        "contract": contract or None,
        "board": asset.get("board"),
        "icdr_route": asset.get("icdr_route"),
        "listing": listing,
        "industry": asset["category"],
        "currency": asset["currency"],
        "quote_unit": asset["quote_unit"],
        "research_date": doc["research_as_of"],
        "financials_through": doc.get("financials_through"),
        "reporting_basis": doc.get("reporting_basis"),
        "hook": doc["hook"],
        "kpis": kpis,
        "chapters": chapters,
        "chapter_count": len(chapters),
        "datasets": doc["datasets"],
        "tracking": copy.deepcopy(doc.get("tracking")),
        "sources": sources,
    }
