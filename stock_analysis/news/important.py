"""Build dated editorial briefs from eligible feed records."""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import re

from .matching import important_candidates
from .sources import MARKET_SOURCE_IDS, TECH_SOURCE_IDS

IST = timezone(timedelta(hours=5, minutes=30))
_STOP = {"a", "an", "and", "as", "for", "in", "is", "it", "of", "on", "the", "to", "with"}


def headline_key(title):
    return " ".join(re.findall(r"\w+", title.casefold()))


def same_event(left, right):
    first, second = headline_key(left), headline_key(right)
    if first == second:
        return True
    a, b = set(first.split()) - _STOP, set(second.split()) - _STOP
    numbers = lambda terms: {term for term in terms if term.isdecimal()}
    return len(a & b) >= 5 and len(a & b) / len(a | b) >= .8 and numbers(a) == numbers(b)


def build_important_news(items, source_status, market_ids, clean):
    groups = []
    for category, candidates in important_candidates(items, market_ids).items():
        for score, item in candidates:
            day = datetime.fromisoformat(item.published_at).astimezone(IST).date().isoformat()
            group = next((row for row in groups if row["day"] == day and
                          any(item.url == source.url or same_event(item.title, source.title)
                              for source in row["sources"])), None)
            if group is None:
                # Store extra candidates for the page to merge across multiple runs on the same day.
                if sum(row["day"] == day and row["category"] == category for row in groups) < 8:
                    groups.append({"day": day, "category": category, "score": score, "sources": [item]})
            elif len(group["sources"]) < 3 and all(source.source_id != item.source_id for source in group["sources"]):
                group["sources"].append(item)
    events = []
    for group in groups:
        primary, *others = group["sources"]
        earliest = min(item.published_at for item in group["sources"])
        snippets = []
        for item in group["sources"]:
            snippet = clean(item.summary, 25)
            if snippet and not same_event(snippet, primary.title) and all(not same_event(snippet, text) for _, text in snippets):
                snippets.append((item.source_name, snippet))
        events.append({
            "key": sha256(primary.url.encode()).hexdigest()[:20],
            "category": group["category"],
            "title": primary.title,
            "published_at": earliest,
            "updated_at": max(item.published_at for item in group["sources"]),
            "summary": snippets[0][1] if snippets else "",
            "report": [{"publisher": publisher, "text": text} for publisher, text in snippets],
            "item_ids": [primary.item_id, *(item.item_id for item in others)],
            "priority": group["score"] + len(others),
        })

    coverage = {}
    for category, sources in (("markets", MARKET_SOURCE_IDS), ("technology", TECH_SOURCE_IDS)):
        states = [source_status[source] for source in sources if source in source_status]
        healthy = sum(str(state).startswith("ok:") for state in states)
        coverage[category] = "unavailable" if not healthy else "partial" if healthy < len(states) else "complete"
    return {"events": events, "coverage": coverage}
