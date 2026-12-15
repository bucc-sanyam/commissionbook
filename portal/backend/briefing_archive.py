"""Read only published briefing payloads and group them by publication date in IST."""
from datetime import date, datetime, time, timedelta, timezone
import re

from portal.backend import analysis_repository as repo
from portal.backend.daily_briefing import IST, _item, assessment_view, briefing_label, event_content, summary_lead
from stock_analysis.news.editorial import distinct_facts, same_event
from stock_analysis.news.feeds import canonical_url
from stock_analysis.news.matching import index_eligible
from stock_analysis.news.sections import PER_SECTION, SECTIONS

CATEGORIES = tuple(key for key, _ in SECTIONS)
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
    for row in records:
        stamp = _moment(row.get("published_at"))
        if not stamp or row.get("category") not in CATEGORIES or not row.get("title"):
            continue
        urls = {}
        for iid in row.get("item_ids", ()):
            item = _item(briefing, iid) or {}
            url = canonical_url(item.get("url") or "")
            if url and url.startswith("https://"):
                urls[url] = {"url": url, "publisher": item.get("source") or "Original source"}
        if not urls:
            continue
        key = re.sub(r"[^a-zA-Z0-9-]", "-", f"{briefing['briefing_id']}-{row['key']}")
        title, report = event_content(briefing, row)
        if not title:
            continue
        yield {**row, "title": title, "stamp": stamp, "anchor": f"news-{key}", "sources": urls,
               "update_stamp": _moment(row.get("updated_at")) or stamp, "report": report}


def _merge_events(rows):
    merged = []
    ordered = sorted(rows, key=lambda row: (not row.get("already_covered"), row.get("priority", 0),
                                            row.get("updated_at") or row["published_at"]), reverse=True)
    for row in ordered:
        prior = next((item for item in merged if item["sources"].keys() & row["sources"].keys()
                      or same_event(item["title"], row["title"])), None)
        if prior is None:
            merged.append(row.copy())
        else:
            same_url = len(prior["sources"]) == 1 and prior["sources"].keys() == row["sources"].keys()
            prior["sources"].update(row["sources"])
            newer = row["update_stamp"] > prior["update_stamp"]
            if newer:
                prior.update(update_stamp=row["update_stamp"], updated_at=row.get("updated_at") or row["published_at"])
            # A live URL may have moved on to a new price or decision. Keep the latest version intact.
            if same_url or not same_event(prior["title"], row["title"]):
                if newer:
                    prior.update(title=row["title"], report=row["report"])
                continue
            parts = row["report"] + prior["report"] if newer else prior["report"] + row["report"]
            prior["report"] = distinct_facts(prior["title"], parts)
    for event in merged:
        event["summary"] = event["report"][0]["text"] if event["report"] else ""
        event["details"] = event["report"][1:]
        if event["report"]:
            # Keep the outlet behind the selected detail first, even with several sources.
            publisher = event["report"][0].get("publisher")
            event["sources"] = dict(sorted(event["sources"].items(), key=lambda pair: pair[1]["publisher"] != publisher))
    return {category: [row for row in merged if row["category"] == category][:PER_SECTION] for category in CATEGORIES}


def briefing_events(briefing):
    return _merge_events(list(_run_events(briefing)))


def library_highlights(briefing, *, per_section=2, exclude=()):
    """Return compact per-section story highlights for the library landing pulse card."""
    if not briefing:
        return []
    groups = briefing_events(briefing)
    seen = list(exclude)
    out = []
    for key, label in SECTIONS:
        taken = 0
        for event in groups.get(key, ()):
            if taken >= per_section:
                break
            if any(same_event(event["title"], prior) for prior in seen):
                continue
            first_src = next(iter(event["sources"].values()), None)
            if not first_src:
                continue
            seen.append(event["title"])
            out.append({
                "category": key,
                "section_label": label,
                "title": event["title"],
                "summary": event.get("summary") or "",
                "url": first_src["url"],
                "source": first_src["publisher"],
                "anchor": event["anchor"],
            })
            taken += 1
    return out


def briefing_view(briefing, groups):
    """Keep duplicate headlines out of the lead and impact cards, including older saved runs."""
    market = briefing.get("market") or {}
    events = [event for category in CATEGORIES for event in groups.get(category, ())]
    lead = summary_lead(briefing)
    if lead and any(same_event(lead, event["title"]) or any(same_event(lead, part["text"])
                    for part in event["report"]) for event in events):
        lead = ""
    shown = {url: event["anchor"] for event in events for url in event["sources"]}
    mentioned = set()

    def compact(assessment, *, index_id=None):
        assessment = assessment_view(briefing, assessment)
        citations = assessment["items"]
        if not citations:
            return assessment
        # One directly relevant headline per card. When covered above, link back to it.
        source = citations[0]
        title = source["title"]
        if index_id is not None and not index_eligible(title, index_id):
            return {"id": index_id, "impact": "none", "label": "No material news",
                    "confidence": "low", "horizon": "days", "summary": "",
                    "why": "", "items": [], "item_ids": [], "context": "", "headline": ""}
        url = canonical_url(source.get("url") or "")
        anchor = shown.get(url) or next((event["anchor"] for event in events
                                         if same_event(event["title"], title)), None)
        repeated = anchor or title in mentioned
        mentioned.add(title)
        return {**assessment, "headline": "" if repeated else title,
                "summary": "" if repeated else assessment["summary"],
                "source": source.get("source"), "href": "#" + anchor if anchor else url}

    return {**briefing, "lead": lead,
            "market": {**market, "indices": {k: compact(v, index_id=k) for k, v in (market.get("indices") or {}).items()}},
            "assets": {k: compact(v) for k, v in (briefing.get("assets") or {}).items()}}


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
        for update in record["updates"]:
            update["briefing"] = briefing_view(update["briefing"], record["groups"])
        record["overview"] = record["updates"][0]["briefing"]["lead"] if record["updates"] else ""
        out.append(record)
    return out, (selected[-1] if selected and (more or len(days) > PAGE_DAYS) else None)
