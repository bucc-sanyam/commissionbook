"""Read only published briefing payloads and group them by publication date in IST."""
from datetime import date, datetime, time, timedelta, timezone
import re

from portal.backend import analysis_repository as repo
from portal.backend.daily_briefing import IST, briefing_label, summary_lead
from stock_analysis.news.feeds import canonical_url
from stock_analysis.news.important import same_event

CATEGORIES = ("markets", "technology")
PAGE_DAYS = 7
WINDOW_DAYS = 14
# Fetched news may predate the run window cutoff. Include later runs when paging back.
LOOKAHEAD_DAYS = 4


def _moment(*values):
    for value in values:
        try:
            stamp = datetime.fromisoformat(value)
            return (stamp if stamp.tzinfo else stamp.replace(tzinfo=timezone.utc)).astimezone(IST)
        except (ValueError, TypeError):
            continue
    return None


def publication_time(briefing):
    return _moment((briefing.get("refresh") or {}).get("published_at"), briefing.get("published_at"),
                   briefing.get("generated_at"), briefing.get("created_at"))


def _boundary(day):
    return datetime.combine(day, time(), IST).astimezone(timezone.utc).isoformat()


def _legacy_events(briefing):
    items = briefing.get("items") or {}
    for row in (briefing.get("market") or {}).get("key_items") or ():
        if item := items.get(row.get("item_id")):
            yield {"key": row["item_id"], "category": "markets", "title": item.get("title"),
                   "published_at": item.get("published_at"), "item_ids": [row["item_id"]]}


def _run_events(briefing):
    important = briefing.get("important_news") or {}
    records = important.get("events", ()) if important else _legacy_events(briefing)
    items = briefing.get("items") or {}
    for row in records:
        stamp = _moment(row.get("published_at"))
        if not stamp or row.get("category") not in CATEGORIES or not row.get("title"):
            continue
        urls = {}
        for iid in row.get("item_ids", ()):
            item = items.get(iid) or {}
            url = canonical_url(item.get("url") or "")
            if url and url.startswith("https://"):
                urls[url] = {"url": url, "publisher": item.get("source") or "Original source"}
        if not urls:
            continue
        key = re.sub(r"[^a-zA-Z0-9-]", "-", f"{briefing['briefing_id']}-{row['key']}")
        yield {**row, "stamp": stamp, "anchor": f"news-{key}", "sources": urls}


def _merge_events(rows):
    merged = []
    ordered = sorted(rows, key=lambda row: (row.get("priority", 0), row.get("updated_at") or row["published_at"]), reverse=True)
    for row in ordered:
        prior = next((item for item in merged if item["sources"].keys() & row["sources"].keys()
                      or same_event(item["title"], row["title"])), None)
        if prior is None:
            merged.append(row.copy())
        else:
            prior["sources"] = {**row["sources"], **prior["sources"]}
            if not prior.get("summary"):
                prior["summary"] = row.get("summary")
                prior["report"] = row.get("report")
    return {category: [row for row in merged if row["category"] == category][:3] for category in CATEGORIES}


def briefing_events(briefing):
    return _merge_events(list(_run_events(briefing)))


def _new_day(day):
    return {"date": day, "events": [], "updates": [], "coverage": {}}


def _add_run(days, briefing, lower, upper):
    for event in _run_events(briefing):
        day = event["stamp"].date()
        if lower <= day < upper:
            days.setdefault(day, _new_day(day))["events"].append(event)
    if not (stamp := publication_time(briefing)) or not lower <= stamp.date() < upper:
        return
    record = days.setdefault(stamp.date(), _new_day(stamp.date()))
    record["updates"].append({"briefing": briefing, "stamp": stamp, "label": briefing_label(briefing)})
    for category, health in ((briefing.get("important_news") or {}).get("coverage") or {}).items():
        # Best coverage among the day's published runs. An outage in an individual run remains visible there.
        grades = {"unavailable": 0, "partial": 1, "complete": 2}
        if grades.get(health, -1) > grades.get(record["coverage"].get(category), -1):
            record["coverage"][category] = health


def archive_page(*, today: date, before: date | None = None):
    upper = min(before or today + timedelta(days=1), today + timedelta(days=1))
    lower = upper
    days = {} if before else {today: _new_day(today)}
    more = True
    while len(days) <= PAGE_DAYS and more:
        end = min(lower + timedelta(days=LOOKAHEAD_DAYS), today + timedelta(days=1))
        start = lower - timedelta(days=WINDOW_DAYS)
        for briefing in repo.published_briefings_between(_boundary(start), _boundary(end)):
            _add_run(days, briefing, start, lower)
        lower = start
        more = repo.has_published_briefings_before(_boundary(lower))
    selected = sorted(days, reverse=True)[:PAGE_DAYS]
    out = []
    for day in selected:
        record = days[day]
        record["groups"] = _merge_events(record.pop("events"))
        record["updates"].sort(key=lambda row: row["stamp"], reverse=True)
        record["overview"] = summary_lead(record["updates"][0]["briefing"], 1) if record["updates"] else ""
        out.append(record)
    return out, (selected[-1] if selected and (more or len(days) > PAGE_DAYS) else None)
