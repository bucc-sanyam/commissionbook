"""Build dated editorial briefs from eligible feed records."""
from datetime import datetime, timedelta, timezone
from hashlib import sha256

from .editorial import distinct_facts, same_event
from .matching import _is_equity_ticker_story, important_candidates, is_stock_specific
from .sections import PER_SECTION
from .sources import INDIA_SOURCE_IDS, MARKET_SOURCE_IDS, TECH_SOURCE_IDS, WORLD_SOURCE_IDS

IST = timezone(timedelta(hours=5, minutes=30))


def build_important_news(items, source_status, market_ids, clean, previous=()):
    groups = []
    for category, candidates in important_candidates(items, market_ids).items():
        for score, item in candidates:
            day = datetime.fromisoformat(item.published_at).astimezone(IST).date().isoformat()
            group = next((row for row in groups if row["day"] == day and
                          any(item.url == source.url or same_event(item.title, source.title)
                              for source in row["sources"])), None)
            if group is None:
                # Bound the editorial choices for each day and category before sending them to Gemini.
                if sum(row["day"] == day and row["category"] == category for row in groups) < 2 * PER_SECTION:
                    groups.append({"day": day, "category": category, "score": score, "sources": [item]})
            elif len(group["sources"]) < 4 and all(source.source_id != item.source_id and source.source_name != item.source_name for source in group["sources"]):
                group["sources"].append(item)
    events = []
    for group in groups:
        group["sources"].sort(key=lambda item: (item.source_id == "gn_in_biz", item.kind != "official"))
        primary, *others = group["sources"]
        earliest = min(item.published_at for item in group["sources"])
        report = distinct_facts(primary.title, [
            {"publisher": item.source_name, "text": clean(item.summary, 150), "item_id": item.item_id}
            for item in group["sources"] if item.source_id != "gn_in_biz"
        ])
        if group["category"] == "markets":
            report = [part for part in report if not is_stock_specific(part["text"])]
        else:
            report = [part for part in report if not _is_equity_ticker_story(part["text"])]
        prior = next((event for event in previous if same_event(event["title"], primary.title)), None)
        old_text = {part["text"] for part in prior.get("report", ())} if prior else set()
        signature = sha256("\n".join(sorted(part["text"] for part in report)).encode()).hexdigest()[:20]
        unchanged = prior and (prior.get("fact_signature") == signature or all(part["text"] in old_text for part in report))
        if prior and not unchanged:
            report = [part for part in report if part["text"] not in old_text]
        events.append({
            "key": sha256(primary.url.encode()).hexdigest()[:20],
            "category": group["category"],
            "title": primary.title,
            "published_at": earliest,
            "updated_at": max(item.published_at for item in group["sources"]),
            "summary": report[0]["text"] if report else "",
            "fact_signature": signature,
            "already_covered": bool(unchanged),
            "report": report,
            "item_ids": [primary.item_id, *(item.item_id for item in others)],
            "priority": group["score"] + len(others),
        })

    coverage = {}
    for category, sources in (("india", INDIA_SOURCE_IDS), ("world", WORLD_SOURCE_IDS),
                              ("markets", MARKET_SOURCE_IDS), ("technology", TECH_SOURCE_IDS)):
        states = [source_status[source] for source in sources if source in source_status]
        healthy = sum(str(state).startswith("ok:") for state in states)
        coverage[category] = "unavailable" if not healthy else "partial" if healthy < len(states) else "complete"
    return {"events": events, "coverage": coverage}
