"""Assemble, validate and resume a news-impact briefing."""
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import Counter
from dataclasses import replace

from .editorial import _END, item_facts, same_event, select_stories, title_and_source
from .gemini_client import GeminiError, generate_json
from .important import build_important_news
from .matching import index_eligible, is_stock_specific, market_items, match_assets
from .prompts import ASSETS_SCHEMA, MARKET_SCHEMA, SYSTEM_INSTRUCTION, render_assets_input, render_market_input

DISCLAIMER = ("Generated automatically by Google Gemini from the linked headlines. It can be wrong or incomplete "
              "and is not investment advice. Read the original sources before acting.")
IMPACT_LABELS = {"positive": "Supportive", "negative": "Headwind", "mixed": "Mixed", "neutral": "Neutral",
                 "unclear": "Unclear", "none": "No material news"}
NO_NEWS = "No material news in the monitored sources."
WITHHELD = "Coverage incomplete. The available sources could not support this update."
_INSTRUCTIONS = re.compile(
    r"\b(?:ignore|override|disregard)\b.{0,45}\b(?:rules|instructions|prompt)\b"
    r"|\b(?:system prompt|admin signal|you are now|return (?:json|only))\b", re.I
)
_RUPEES = re.compile(r"\b(?:Rs|RS|INR)\.?\s?(?=\d)")
_MODAL = r"\b(?:will|could|may|might|can|likely\s+to|set\s+to|expected\s+to|poised\s+to)\s+"
_MOVE = r"(?:rise|fall|rally|drop|climb|slide|surge|jump|gain|lose|decline|reach|hit|touch|test|retest|cross|breach)"
_LEVEL = r"(?:[₹$]\s?\d|\b\d{1,3}(?:,\d{2,3})+\b|\b(?!(?:19|20)\d\d\b)\d{4,}\b|\b\d+(?:\.\d+)?\s?(?:lakh|crore|points?|pts)\b)"
_ADVICE = re.compile("|".join((
    r"\b(?:strong\s+)?(?:buy|sell|hold|accumulate|reduce|exit)\s+(?:rating|call|signal|recommendation)\b",
    r"\b(?:upgraded|downgraded|upgrades|downgrades|rated|rating\s+of)\s+(?:the\s+(?:stock|shares?)\s+|it\s+)?(?:to\s+|as\s+)?['\"‘“]?"
    r"(?:buy|sell|hold|accumulate|reduce|add|neutral|overweight|underweight|outperform|underperform)\b",
    r"\b(?:we|you|investors?|traders?)\s+(?:should|must|may\s+want\s+to)\s+(?:consider\s+|look\s+to\s+)?(?:buy|sell|hold|accumulate|exit|book|short|add|avoid)",
    r"^\W*(?:buy|sell|accumulate|book\s+profits?)\b(?![-‐])",
    r"\b(?:better buy|buy or sell|buy,? sell or hold|stocks? to (?:buy|sell)|multibagger|price forecast|"
    r"should (?:you|investors|traders) (?:buy|sell|hold)|opportunity to buy)\b",
    r"\bbuy\s+(?:on|the)\s+dips?\b",
    r"(?<!inflation\s)(?<!deficit\s)\b(?:targets?|stop[- ]?loss(?:es)?|price\s+objectives?)\b[^.]{0,30}\d",
    _MODAL + _MOVE + r"\s+(?:to|towards?|near|above|below|past|beyond)\s+[₹$]?\s?\d",
    _MODAL + _MOVE + r"\b[^.]{0,30}?" + _LEVEL,
    _MODAL + _MOVE + r"\s+(?:by\s+|another\s+|up\s+to\s+|as\s+much\s+as\s+)*\d+(?:\.\d+)?\s?(?:%|per\s?cent|percent)",
    r"\b\d{1,3}(?:\.\d+)?\s?(?:%|per\s?cent|percent)\s+(?:probability|chance|odds|likelihood)\b",
    r"\b(?:probability|chance|likelihood)\b[^.]{0,20}\d",
    r"(?<!\bat\s)\bodds\b[^.]{0,20}\d")), re.I)


def _clean_text(value, words):
    if not isinstance(value, str):
        return ""
    value = re.sub(r"https?://\S+|www\.\S+", "", value, flags=re.I)
    value = _RUPEES.sub("₹", value)
    sentences = re.split(_END + r"\s+", value.strip())
    value = " ".join(s.strip() for s in sentences if s.strip() and not _ADVICE.search(s.strip()))
    parts = value.split()
    if len(parts) > words:
        clipped = " ".join(parts[:words])
        ends = list(re.finditer(_END + r"(?:\s|$)", clipped))
        value = clipped[:ends[-1].end()].strip() if ends else clipped.rstrip(" ,;:") + "…"
    if len(value) > words * 8:                       # a long unbroken token is not a word count problem
        value = value[:words * 8].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"
    return value


def _distinct_ids(keys, items):
    distinct = []
    for key in keys:
        if not any(same_event(items[key].title, items[other].title) for other in distinct):
            distinct.append(key)
    return distinct


def _clean_assessment(raw, allowed_items, drivers=()):
    impact, confidence, horizon = raw.get("impact"), raw.get("confidence"), raw.get("horizon")
    if not isinstance(impact, str) or impact not in IMPACT_LABELS or confidence not in ("low", "medium", "high") or horizon not in ("days", "weeks", "months"):
        return None
    cited = raw.get("item_ids") if isinstance(raw.get("item_ids"), list) else []
    cited = list(dict.fromkeys(x for x in cited if isinstance(x, str) and x in allowed_items))
    if not cited or impact == "none":
        return None
    cited = _distinct_ids(cited, allowed_items)[:3]
    # Never apply a fact offset to a different item if a citation was rejected.
    offset = raw.get("fact_index")
    facts = item_facts(allowed_items[cited[0]])
    summary = facts[offset] if (type(offset) is int and 0 <= offset < len(facts)
                                and raw["item_ids"][0] == cited[0]) else ""
    index = raw.get("driver_index")
    driver = ""
    if type(index) is int and 0 <= index < len(drivers) and isinstance(drivers[index], str):
        original = drivers[index]
        if not _INSTRUCTIONS.search(original):
            driver = _clean_text(original, 38)
    return {"id": raw["id"], "impact": impact, "label": IMPACT_LABELS[impact], "confidence": confidence,
            "horizon": horizon, "summary": summary, "why": f"Related research driver · {driver}" if driver else "",
            "item_ids": cited, "summary_item_id": cited[0] if summary else None, "watch_next": None,
            "evidence_format": "attributed_headlines_v1"}


def _unique_rows(entries):
    rows = [entry for entry in entries if isinstance(entry, dict) and isinstance(entry.get("id"), str)]
    counts = Counter(row["id"] for row in rows)
    return {row["id"]: row for row in rows if counts[row["id"]] == 1}


def _none(identifier):
    return {"id": identifier, "impact": "none", "label": IMPACT_LABELS["none"], "confidence": "low", "horizon": "days",
            "summary": NO_NEWS, "why": "", "item_ids": [], "watch_next": None}


def build_daily_briefing(*, slot, now, since, items, source_status, assets, indices, config, deadline,
                         existing=None, generate=None, previous_events=()):
    if not config.enabled:
        raise GeminiError("not_configured")
    generate = generate or generate_json
    existing = existing or {}
    old_items = dict(existing.get("items") or {})
    # Item IDs are per collection run. Prevent old citations silently changing destination on resume.
    reserved = set(old_items) | {item.item_id for item in items}
    next_id = max([int(x[1:]) for x in reserved if re.fullmatch(r"N\d+", x)] or [0]) + 1
    remapped = []
    for item in items:
        if _INSTRUCTIONS.search(f"{item.title} {item.summary} {item.source_name}"):
            continue
        title, source = title_and_source(item.title, item.source_name, item.source_id)
        item = replace(item, title=title, source_name=source,
                       summary="" if item.source_id == "gn_in_biz" else _clean_text(item.summary, 150))
        if (not item.title or _clean_text(item.title, 90) != item.title.strip()
                or re.search(r"\b(?:recruitment|walk[- ]in interview|job vacancies)\b", item.title, re.I)):
            continue
        ident = item.item_id
        if ident in old_items and old_items[ident].get("url") != item.url:
            while f"N{next_id}" in reserved:
                next_id += 1
            ident = f"N{next_id}"
            next_id += 1
        reserved.add(ident)
        remapped.append(replace(item, item_id=ident))
    items = remapped
    lookup = {item.item_id: item for item in items}
    market = market_items(items, limit=config.max_market_items)
    important = build_important_news(items, source_status, {item.item_id for item in market}, _clean_text, previous_events)
    events = important["events"]
    matches = match_assets(items, assets, per_asset=config.max_items_per_asset)
    macro = [x.item_id for x in market[:config.max_macro_items_per_call]]
    failed, remaining = [], []
    healthy = any(str(status).startswith("ok:") for source, status in source_status.items()
                  if source not in {"gdelt", "google_news", "discovery"})
    discovery_complete = source_status.get("google_news") not in {"incomplete", "unavailable"}
    if not healthy:
        failed.append({"scope": "sources", "code": "coverage_incomplete"})
    if not discovery_complete:
        failed.append({"scope": "discovery", "code": "coverage_incomplete"})
    assessments = dict(existing.get("assets") or {})
    market_result = existing.get("market")
    if (market_result or {}).get("coverage_incomplete"):
        market_result = None

    def call(prompt, schema, tokens):
        for attempt in range(2):
            available = deadline - time.monotonic()
            if available < 6:
                raise GeminiError("deadline")
            try:
                result = generate(api_key=config.api_key, model=config.model, system_instruction=SYSTEM_INSTRUCTION,
                                  prompt=prompt, schema=schema, timeout=min(config.timeout_seconds, available - 2),
                                  max_output_tokens=tokens)
                if not isinstance(result, dict):
                    raise GeminiError("bad_json")
                expected = ("indices", "key_items") if schema is MARKET_SCHEMA else ("assets",)
                if any(not isinstance(result.get(key), list) for key in expected):
                    raise GeminiError("bad_json")
                return result
            except GeminiError as exc:
                if attempt or exc.code not in ("rate_limited", "server") or deadline - time.monotonic() < 8:
                    raise
                time.sleep(2)

    if not market_result and deadline - time.monotonic() >= 6:
        try:
            response = call(render_market_input(slot_label=slot, now=now, since=since, items=market,
                                                indices=indices, events=events), MARKET_SCHEMA, 4096)
            select_stories(events, response.get("stories"))
            allowed = {x.item_id: x for x in market}
            index_out = {}
            rows = _unique_rows(response["indices"])
            for index in indices:
                entry = rows.get(index.index_id)
                eligible = {key: item for key, item in allowed.items() if index_eligible(item.title, index.index_id)}
                clean = _clean_assessment(entry, eligible) if entry else None
                if clean:
                    if is_stock_specific(clean["summary"]):
                        clean.update(summary="", summary_item_id=None)
                    index_out[clean["id"]] = clean
                elif healthy and (not eligible or (entry and entry.get("impact") == "none" and not entry.get("item_ids"))):
                    index_out[index.index_id] = _none(index.index_id)
            keys = list(dict.fromkeys(
                row["item_id"] for row in response["key_items"] if isinstance(row, dict)
                and isinstance(row.get("item_id"), str) and row["item_id"] in allowed
            ))
            keys = _distinct_ids(keys, allowed)[:5]
            fresh = [event for event in events if event["category"] == "markets"
                     and event["report"] and not event["already_covered"]]
            lead = max(fresh, key=lambda event: event["priority"])["report"][0] if fresh and keys else None
            incomplete = len(index_out) != len(indices) or (bool(allowed) and not keys) or not healthy
            if incomplete:
                failed.append({"scope": "market", "code": "coverage_incomplete"})
            market_result = {
                "summary": lead["text"] if lead else ("" if keys else (NO_NEWS if healthy and not allowed else WITHHELD)),
                "summary_item_id": lead["item_id"] if lead else None,
                "key_items": [{"item_id": key, "why": ""} for key in keys], "indices": index_out,
                "coverage_incomplete": incomplete,
            }
        except GeminiError as exc:
            failed.append({"scope": "market", "code": exc.code})
    elif not market_result:
        failed.append({"scope": "market", "code": "deadline"})

    for asset in assets:
        if healthy and discovery_complete and not matches.get(asset.asset_id) and deadline - time.monotonic() >= 6:
            assessments.setdefault(asset.asset_id, _none(asset.asset_id))
    pending = [a for a in assets if a.asset_id not in assessments]
    chunks = [pending[i:i + config.max_assets_per_call] for i in range(0, len(pending), config.max_assets_per_call)]

    def run_chunk(chunk):
        prompt = render_assets_input(slot_label=slot, now=now, since=since, assets=chunk, items_by_id=lookup, matches=matches, macro_ids=macro)
        return call(prompt, ASSETS_SCHEMA, 4096)

    with ThreadPoolExecutor(max_workers=config.max_parallel_calls) as pool:
        futures = {pool.submit(run_chunk, chunk): (n, chunk) for n, chunk in enumerate(chunks, 1)
                   if deadline - time.monotonic() >= 6}
        scheduled = {a.asset_id for _, chunk in futures.values() for a in chunk}
        remaining.extend(a.asset_id for a in pending if a.asset_id not in scheduled)
        for future in as_completed(futures):
            n, chunk = futures[future]
            try:
                rows = _unique_rows(future.result()["assets"])
                for a in chunk:
                    entry = rows.get(a.asset_id)
                    allowed = {key: lookup[key] for key in matches.get(a.asset_id, [])}
                    clean = _clean_assessment(entry, allowed, a.drivers) if entry else None
                    if clean:
                        assessments[clean["id"]] = clean
                    else:
                        failed.append({"scope": a.asset_id, "code": "unsupported_assessment"})
                        remaining.append(a.asset_id)
            except GeminiError as exc:
                if exc.code != "deadline":
                    failed.append({"scope": f"chunk-{n}", "code": exc.code})
                remaining.extend(a.asset_id for a in chunk)

    cited = set()
    for assessment in list(assessments.values()) + list((market_result or {}).get("indices", {}).values()):
        cited.update(assessment.get("item_ids", []))
    cited.update(x["item_id"] for x in (market_result or {}).get("key_items", []))
    if (market_result or {}).get("summary_item_id"):
        cited.add(market_result["summary_item_id"])
    if market_result is existing.get("market") and market_result and existing.get("important_news"):
        # A retry of the asset batch must not undo the editor's choices for unchanged sources.
        important = existing["important_news"]
    editorial_ids = {item_id for entry in important["events"] for item_id in entry["item_ids"]}
    resolved = {k: v for k, v in old_items.items() if k in cited or k in editorial_ids}
    for k in cited | editorial_ids:
        if k in lookup:
            item = lookup[k]
            resolved[k] = {"title": item.title, "url": item.url, "source": item.source_name,
                           "kind": item.kind, "published_at": item.published_at,
                           "source_id": item.source_id}
    succeeded = bool(market_result or assessments)
    accepted = Counter(item.source_id for item in items)
    matched = Counter(lookup[key].source_id for key in {key for keys in matches.values() for key in keys})
    cited_counts = Counter(item["source_id"] for item in resolved.values() if item.get("source_id"))
    coverage = {source: {"status": state, "in_window": accepted[source],
                         "matched": matched[source], "cited": cited_counts[source]}
                for source, state in source_status.items()}
    return {"slot": slot, "generated_at": now.isoformat(), "window": {"from": since.isoformat(), "to": now.isoformat()},
            "model": config.model, "status": ("partial" if failed or remaining else "complete") if succeeded else "failed",
            "market": market_result, "important_news": important, "assets": assessments, "items": resolved, "remaining": remaining,
            "failed": failed, "sources_status": source_status, "source_coverage": coverage, "disclaimer": DISCLAIMER}
