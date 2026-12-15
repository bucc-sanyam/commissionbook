"""Fetch bounded RSS/Atom headlines; never fetch article bodies."""
import hashlib
import html
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from time import monotonic
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit

import httpx
from defusedxml import ElementTree

from .models import NewsItem
from .sources import FEEDS, GOOGLE_NEWS_SEARCH_RSS

USER_AGENT = "AlderVaneResearchBot/1.0 (+https://alder-vane.vercel.app)"
MAX_BYTES = 2 * 1024 * 1024
IST = timezone(timedelta(hours=5, minutes=30))
_TOPIC_NAME = "Google News India Business"
_PUBLISHERS = {feed.name.casefold() for feed in FEEDS if feed.kind == "publisher"} | {
    "economic times", "business line", "reuters", "bloomberg", "moneycontrol",
}


def canonical_url(value):
    try:
        parts = urlsplit(value.strip())
        if parts.scheme.lower() not in ("http", "https") or not parts.hostname or parts.username or parts.password:
            return None
        query = urlencode([(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
                           if not k.lower().startswith("utm_") and k.lower() not in {"fbclid", "gclid", "ocid"}])
        return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path, query, ""))
    except (ValueError, AttributeError):
        return None


def clean_text(value, limit):
    text = re.sub(r"[\u200b-\u200d\u2060\ufeff]", "", html.unescape(value or ""))
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()
    if len(text) > limit:
        text = text[:limit].rsplit(" ", 1)[0] or text[:limit]
    return text


def google_topic_title(title, publisher=_TOPIC_NAME):
    """Separate Google News outlet metadata, including conservative recovery for old topic rows."""
    title = clean_text(title, 400)
    publisher = clean_text(publisher, 100) or _TOPIC_NAME
    if publisher in {_TOPIC_NAME, "Google News"} and re.search(r" [–—-] ", title):
        # Older records retained only the aggregator name. A dash can also introduce a subtitle.
        suffix = re.split(r" [–—-] ", title)[-1]
        if suffix.casefold() in _PUBLISHERS or re.fullmatch(r"(?:[a-z0-9-]+\.)+(?:com|in|org|net|uk)", suffix, re.I):
            publisher = suffix
    title = re.sub(r" [–—-] " + re.escape(publisher) + r"$", "", title, flags=re.I)
    return title, publisher


def parse_published(value, naive_tz="IST"):
    value = (value or "").strip()
    dt = None
    for parser in (parsedate_to_datetime, lambda v: datetime.strptime(v, "%d %b, %Y %z"),
                   lambda v: datetime.strptime(v, "%d-%b-%Y %H:%M:%S"),
                   lambda v: datetime.fromisoformat(v.replace("Z", "+00:00"))):
        try:
            dt = parser(value)
            if dt is not None:
                break
        except (ValueError, TypeError, OverflowError):
            continue
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc if naive_tz == "UTC" else IST)
    return dt.astimezone(timezone.utc)


def fetch_feed(feed, *, client, timeout, deadline=None):
    """Return the feed body. `timeout` bounds the whole fetch, not only each socket read."""
    stop = monotonic() + timeout
    if deadline is not None:
        stop = min(stop, deadline)
    url = feed.url
    for redirects in range(4):
        if urlsplit(url).scheme.lower() != "https":
            raise ValueError("unsafe_redirect")
        left = stop - monotonic()
        if left <= 0:
            raise ValueError("timeout")
        headers = {"User-Agent": USER_AGENT, "Accept-Encoding": "identity"}
        with client.stream("GET", url, headers=headers, timeout=left, follow_redirects=False) as response:
            if response.status_code in (301, 302, 303, 307, 308):
                if redirects == 3 or not response.headers.get("location"):
                    raise ValueError("redirect_error")
                url = urljoin(url, response.headers["location"])
                continue
            response.raise_for_status()
            data = bytearray()
            for chunk in response.iter_bytes():
                data.extend(chunk)
                if len(data) > MAX_BYTES:
                    raise ValueError("too_large")
                if monotonic() > stop:
                    raise ValueError("timeout")
            return bytes(data)
    raise ValueError("redirect_error")


def parse_feed(xml_bytes, feed):
    root = ElementTree.fromstring(xml_bytes, forbid_dtd=True)
    rows = []
    for node in root.findall(".//item"):
        title, publisher, summary = node.findtext("title"), feed.name, node.findtext("description")
        if feed.source_id == "gn_in_biz":
            title, publisher = google_topic_title(title, node.findtext("source"))
            summary = ""
        rows.append({"title": title, "url": node.findtext("link"), "source_name": publisher,
                     "summary": summary,
                     "published": node.findtext("pubDate") or node.findtext("{http://purl.org/dc/elements/1.1/}date")})
    ns = "{http://www.w3.org/2005/Atom}"
    for node in root.findall(".//" + ns + "entry"):
        link = node.find(ns + "link")
        rows.append({"title": node.findtext(ns + "title"), "url": link.get("href") if link is not None else None,
                     "source_name": feed.name,
                     "summary": node.findtext(ns + "summary"),
                     "published": node.findtext(ns + "published") or node.findtext(ns + "updated")})
    return [dict(row, source_id=feed.source_id, kind=feed.kind, naive_tz=feed.naive_tz) for row in rows]


def collect_news(feeds, *, now, since, client=None, timeout=6.0, extra=(), deadline=None):
    """`timeout` limits each feed; `deadline` (a time.monotonic() value) limits the whole collection."""
    owned = client is None
    client = client or httpx.Client()

    def collect(feed):
        try:
            body = fetch_feed(feed, client=client, timeout=timeout, deadline=deadline)
        except httpx.TimeoutException:
            return [], "timeout"
        except httpx.HTTPStatusError as exc:
            return [], f"http_{exc.response.status_code}"
        except ValueError as exc:
            return [], str(exc) if str(exc) in {"too_large", "unsafe_redirect", "redirect_error", "timeout"} else "network_error"
        except Exception:                       # httpx.HTTPError, httpx.InvalidURL and other transport faults
            return [], "network_error"
        try:
            rows = parse_feed(body, feed)
        except Exception:                       # also LookupError for an unknown XML encoding; one feed must not stop the rest
            return [], "parse_error"
        return rows, f"ok:{len(rows)}"

    try:
        with ThreadPoolExecutor(max_workers=10) as pool:
            collected = list(pool.map(collect, feeds))
    finally:
        if owned:
            client.close()
    status = {feed.source_id: result[1] for feed, result in zip(feeds, collected)}
    candidates = []
    rows = [r for result, _ in collected for r in result]
    for row in extra:
        if row.get("source_id") == "gn_in_biz":
            title, publisher = google_topic_title(row.get("title"), row.get("source_name"))
            row = {**row, "title": title, "source_name": publisher}
        rows.append(row)
    for row in rows:
        url = canonical_url(row.get("url") or "")
        published = parse_published(row.get("published") or row.get("published_at") or "", row.get("naive_tz", "UTC"))
        title = clean_text(row.get("title"), 300)
        if not url or not title or not published or not since <= published <= now:
            continue
        # The Google topic description is a list of other headlines, not an article abstract.
        summary = "" if row.get("source_id") == "gn_in_biz" else clean_text(row.get("summary"), 900)
        candidates.append((published, url, title, summary, row))
    # First choose official sources, then direct feeds before syndication and the earliest item for each duplicate.
    candidates.sort(key=lambda c: (c[4].get("kind") != "official", c[4].get("source_id") == "gn_in_biz", c[0]))
    unique, urls, titles = [], set(), set()
    for entry in candidates:
        title_key = "".join(c for c in entry[2].casefold() if c.isalnum())
        if entry[1] in urls or title_key in titles:
            continue
        urls.add(entry[1]); titles.add(title_key); unique.append(entry)
    unique.sort(key=lambda c: c[0], reverse=True)
    items = [NewsItem(f"N{i}", url, title, summary, row.get("source_id", "gdelt"), row.get("source_name", "GDELT"),
                      row.get("kind", "discovery"), date.isoformat(), hashlib.sha1(url.encode()).hexdigest())
             for i, (date, url, title, summary, row) in enumerate(unique, 1)]
    return items, status


def _fetch_google_news_phrase(phrase, *, days=3, deadline):
    try:
        query = urlencode({"q": f'"{phrase}" when:{days}d', "hl": "en-IN", "gl": "IN", "ceid": "IN:en"})
        from .sources import Feed
        feed = Feed("google_news", "Google News", f"{GOOGLE_NEWS_SEARCH_RSS}?{query}", "discovery", "UTC")
        with httpx.Client() as client:
            data = fetch_feed(feed, client=client, timeout=4, deadline=deadline)
        root = ElementTree.fromstring(data, forbid_dtd=True)
    except Exception:
        return None
    out = []
    for node in root.findall(".//item")[:10]:
        title = node.findtext("title") or ""
        src_el = node.find("source")
        src_name = (src_el.text or "").strip() if src_el is not None else "Google News"
        if src_name and title.endswith(f" - {src_name}"):
            title = title[: -len(f" - {src_name}")].strip()
        out.append({
            "url": node.findtext("link"),
            "title": title,
            "summary": "",
            "published": node.findtext("pubDate"),
            "naive_tz": "UTC",
            "source_id": "google_news",
            "source_name": src_name or "Google News",
            "kind": "discovery",
        })
    return out


def discover_gdelt(keywords, *, now, timeout=6, deadline=None, report=None, rotate=0, completed=()):
    phrases = []
    seen = set()
    for k in keywords:
        p = re.sub(r"[^\w\s.-]", "", k or "").strip()
        if len(p) >= 2 and p.casefold() not in seen:
            seen.add(p.casefold())
            phrases.append(p)
    if not phrases:
        return []

    results: list[dict] = []
    stop = min(deadline if deadline is not None else float("inf"), monotonic() + timeout)
    rotate %= len(phrases)
    phrases = phrases[rotate:] + phrases[:rotate]
    checked = set(completed)
    pending = [(hashlib.sha256(phrase.casefold().encode()).hexdigest(), phrase) for phrase in phrases]

    def search(query):
        identity, phrase = query
        if identity in checked:
            return identity, "previously_searched", []
        if monotonic() >= stop:
            return identity, "deferred", []
        rows = _fetch_google_news_phrase(phrase, deadline=stop)
        return (identity, "unavailable", []) if rows is None else (identity, "searched", rows)

    counts = {"searched": 0, "previously_searched": 0, "deferred": 0, "unavailable": 0}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for identity, status, batch in pool.map(search, pending):
            counts[status] += 1
            results.extend(batch)
            if status == "searched":
                checked.add(identity)
    if report is not None:
        report.update({**counts, "fetched": len(results), "completed": sorted(checked)})
    return results
