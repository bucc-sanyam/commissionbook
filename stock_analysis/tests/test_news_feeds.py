import unittest
from datetime import datetime, timedelta, timezone
from time import monotonic
from unittest.mock import patch

import httpx

from stock_analysis.news.feeds import collect_news, google_topic_title, parse_feed, parse_published
from stock_analysis.news.sources import FEEDS, INDIA_SOURCE_IDS, MARKET_SOURCE_IDS, TECH_SOURCE_IDS, WORLD_SOURCE_IDS, Feed

NOW = datetime(2026, 12, 10, 7, tzinfo=timezone.utc)
RSS = b'''<rss><channel><item><title>Bank news</title><link>https://example.org/a?utm_source=x</link><description>Short &amp; useful</description><pubDate>Wed, 09 Dec 2026 18:30:00 GMT</pubDate></item></channel></rss>'''
ATOM = b'''<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Another news</title><link href="https://example.org/b"/><summary>Detail</summary><updated>2026-12-10T06:00:00Z</updated></entry></feed>'''


class NewsFeedTests(unittest.TestCase):
    def test_registry_has_distinct_sources_for_each_news_section(self):
        feeds = {feed.source_id: feed for feed in FEEDS}
        self.assertEqual(len(feeds), len(FEEDS))
        self.assertEqual(len({feed.url for feed in FEEDS}), len(FEEDS))
        sections = (INDIA_SOURCE_IDS, WORLD_SOURCE_IDS, TECH_SOURCE_IDS, MARKET_SOURCE_IDS)
        self.assertEqual(set().union(*sections), set(feeds))
        self.assertEqual(sum(map(len, sections)), len(feeds))
        for group in sections:
            self.assertGreaterEqual(len({feeds[key].name for key in group}), 2)
            self.assertTrue(all(feeds[key].url.startswith("https://") for key in group))
        self.assertIn("mint_technology", TECH_SOURCE_IDS)
        self.assertIn("mint_markets", MARKET_SOURCE_IDS)
        self.assertIn("bbc_world", WORLD_SOURCE_IDS)
        self.assertIn("the_hindu_india", INDIA_SOURCE_IDS)
        self.assertIn("et_commodities", MARKET_SOURCE_IDS)
        self.assertIn("cnbc_world", MARKET_SOURCE_IDS)

    def test_clean_text_strips_zero_width_chars(self):
        from stock_analysis.news.feeds import clean_text
        self.assertEqual(clean_text("Spot gold \u200bwas flat \u2060today.", 100), "Spot gold was flat today.")

    def test_google_topic_uses_publisher_and_ignores_aggregated_description(self):
        topic = Feed("gn_in_biz", "Google News India Business", "https://news.google.com/rss", "publisher")
        title = "Asia stocks rise as chipmakers rebound; AI concerns remain"
        rss = f"""<rss><channel><item><title>{title} – Investing.com</title>
            <source url="https://www.investing.com">Investing.com</source>
            <link>https://news.google.com/rss/articles/one</link>
            <description>{title} Investing.com Global stocks rise Reuters</description>
            <pubDate>Wed, 09 Dec 2026 18:30:00 GMT</pubDate></item></channel></rss>""".encode()
        with httpx.Client(transport=httpx.MockTransport(lambda request: httpx.Response(200, content=rss))) as client:
            items, _ = collect_news([topic], now=NOW, since=NOW - timedelta(days=1), client=client)
        item, = items
        self.assertEqual((item.title, item.source_name, item.summary), (title, "Investing.com", ""))
        self.assertEqual((item.source_id, item.url), ("gn_in_biz", "https://news.google.com/rss/articles/one"))

    def test_google_topic_only_removes_identifiable_publisher_suffixes(self):
        self.assertEqual(google_topic_title("Chip stocks rebound - Investing.com"), ("Chip stocks rebound", "Investing.com"))
        self.assertEqual(google_topic_title("Bank news — BusinessLine"), ("Bank news", "BusinessLine"))
        self.assertEqual(google_topic_title("Bank news - Mint", "Reuters"), ("Bank news - Mint", "Reuters"))
        self.assertEqual(google_topic_title("Bank news - what changed"), ("Bank news - what changed", "Google News India Business"))

    def test_google_topic_dedupes_against_later_direct_story(self):
        row = {"title": "Bank news - Mint", "source_name": "Mint", "source_id": "gn_in_biz",
               "published_at": (NOW - timedelta(hours=2)).isoformat(), "url": "https://news.google.com/rss/articles/bank",
               "summary": "Bank news Mint Other headlines", "kind": "publisher"}
        direct = {**row, "title": "Bank news", "source_id": "mint_markets", "url": "https://example.com/bank",
                  "published_at": NOW.isoformat(), "summary": "The central bank raised reserve requirements."}
        with httpx.Client() as client:
            items, _ = collect_news([], now=NOW, since=NOW - timedelta(days=1), extra=[row, direct], client=client)
        item, = items
        self.assertEqual((item.source_id, item.summary), ("mint_markets", direct["summary"]))

    def test_discovery_retries_only_unsearched_phrases_across_large_batches(self):
        from stock_analysis.news.feeds import discover_gdelt
        phrases = [f"Company {number}" for number in range(25)]
        first, second = {}, {}
        with patch("stock_analysis.news.feeds._fetch_google_news_phrase",
                   side_effect=lambda phrase, **kwargs: None if phrase == "Company 24" else []) as search:
            discover_gdelt(phrases, now=NOW, report=first)
            self.assertEqual(search.call_count, 25)
        with patch("stock_analysis.news.feeds._fetch_google_news_phrase", return_value=[]) as search:
            discover_gdelt(phrases, now=NOW, report=second, completed=first["completed"])
            self.assertEqual(search.call_count, 1)
            self.assertEqual(search.call_args.args[0], "Company 24")
        self.assertEqual(second["previously_searched"], 24)
        self.assertEqual(len(second["completed"]), 25)

    def test_formats(self):
        for value, expected, zone in [("Wed, 09 Dec 2026 18:30:00 GMT", "2026-12-09T18:30:00+00:00", "IST"),
             ("Wed, 09 Dec 2026 18:30:00", "2026-12-09T18:30:00+00:00", "UTC"),
             ("09 Dec, 2026 +0530", "2026-12-08T18:30:00+00:00", "IST"),
             ("09-Dec-2026 10:00:00", "2026-12-09T04:30:00+00:00", "IST"),
             ("2026-12-10T06:00:00Z", "2026-12-10T06:00:00+00:00", "IST")]:
            self.assertEqual(parse_published(value, zone).isoformat(), expected)

    def test_rss_atom_window_dedupe_and_errors(self):
        feeds = [Feed("pub", "Publisher", "https://example.org/rss", "publisher"),
                 Feed("official", "Official", "https://example.org/official", "official"),
                 Feed("atom", "Atom", "https://example.org/atom", "publisher"),
                 Feed("evil", "Evil", "https://example.org/evil", "publisher"),
                 Feed("timeout", "Timeout", "https://example.org/timeout", "publisher")]
        self.assertEqual(parse_feed(ATOM, feeds[2])[0]["url"], "https://example.org/b")

        def handler(request):
            if request.url.path == "/timeout":
                raise httpx.ReadTimeout("hidden details", request=request)
            content = ATOM if request.url.path == "/atom" else RSS
            if request.url.path == "/evil":
                content = b'<!DOCTYPE foo [<!ENTITY x "evil">]><rss>&x;</rss>'
            return httpx.Response(200, content=content)

        with httpx.Client(transport=httpx.MockTransport(handler)) as client:
            items, status = collect_news(feeds, now=NOW, since=NOW - timedelta(hours=36), client=client)
        self.assertEqual([x.item_id for x in items], ["N1", "N2"])
        self.assertEqual(items[1].source_id, "official")
        self.assertEqual(items[1].url, "https://example.org/a")
        self.assertEqual(status["evil"], "parse_error")
        self.assertEqual(status["timeout"], "timeout")

    def test_size_cap(self):
        feed = Feed("big", "Big", "https://example.org/big", "publisher")
        with httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200, content=b"x" * (2 * 1024 * 1024 + 1)))) as client:
            items, status = collect_news([feed], now=NOW, since=NOW - timedelta(days=1), client=client)
        self.assertEqual(items, [])
        self.assertEqual(status["big"], "too_large")

    def test_window_and_title_dedupe(self):
        other = (b'<rss><channel>'
                 b'<item><title>Old news</title><link>https://example.org/old</link><pubDate>Mon, 07 Dec 2026 06:00:00 GMT</pubDate></item>'
                 b'<item><title>Bank   News!</title><link>https://example.org/copy</link><pubDate>Thu, 10 Dec 2026 06:30:00 GMT</pubDate></item>'
                 b'<item><title>Future news</title><link>https://example.org/future</link><pubDate>Thu, 10 Dec 2026 08:00:00 GMT</pubDate></item>'
                 b'</channel></rss>')
        feeds = [Feed("pub", "Publisher", "https://example.org/rss", "publisher"),
                 Feed("other", "Other", "https://example.org/other", "publisher")]
        handler = lambda r: httpx.Response(200, content=other if r.url.path == "/other" else RSS)
        with httpx.Client(transport=httpx.MockTransport(handler)) as client:
            items, _ = collect_news(feeds, now=NOW, since=NOW - timedelta(hours=36), client=client)
        # Outside the window, more than 5 minutes ahead, or the same title as an earlier item: all dropped.
        self.assertEqual([(x.title, x.url) for x in items], [("Bank news", "https://example.org/a")])

    def test_redirect_limits_and_request_headers(self):
        hops = {"/a1": "/a2", "/a2": "/a3", "/a3": "/a4", "/b1": "/b2", "/b2": "/b3", "/b3": "/b4", "/b4": "/b5",
                "/c1": "http://example.org/c2"}

        def handler(request):
            assert request.headers["accept-encoding"] == "identity"
            assert request.headers["user-agent"].startswith("AlderVaneResearchBot/")
            if request.url.path in hops:
                return httpx.Response(302, headers={"location": hops[request.url.path]})
            return httpx.Response(200, content=RSS)
        feeds = [Feed("three", "Three", "https://example.org/a1", "publisher"),
                 Feed("four", "Four", "https://example.org/b1", "publisher"),
                 Feed("downgrade", "Downgrade", "https://example.org/c1", "publisher")]
        with httpx.Client(transport=httpx.MockTransport(handler)) as client:
            _, status = collect_news(feeds, now=NOW, since=NOW - timedelta(hours=36), client=client)
        self.assertEqual(status, {"three": "ok:1", "four": "redirect_error", "downgrade": "unsafe_redirect"})

    def test_one_broken_feed_does_not_stop_the_rest(self):
        def handler(request):
            if request.url.path == "/encoding":
                return httpx.Response(200, content=b'<?xml version="1.0" encoding="x-unknown"?><rss></rss>')
            if request.url.path == "/crash":
                raise RuntimeError("unexpected transport fault")
            return httpx.Response(200, content=RSS)
        feeds = [Feed("good", "Good", "https://example.org/good", "publisher"),
                 Feed("encoding", "Encoding", "https://example.org/encoding", "publisher"),
                 Feed("crash", "Crash", "https://example.org/crash", "publisher")]
        with httpx.Client(transport=httpx.MockTransport(handler)) as client:
            items, status = collect_news(feeds, now=NOW, since=NOW - timedelta(hours=36), client=client)
        self.assertEqual(status, {"good": "ok:1", "encoding": "parse_error", "crash": "network_error"})
        self.assertEqual(len(items), 1)

    def test_slow_feed_hits_its_total_time_limit(self):
        class Drip(httpx.SyncByteStream):
            def __iter__(self):
                for _ in range(100):
                    yield b" "
        clock = iter(range(1000))                   # every reading is one second later
        feed = Feed("slow", "Slow", "https://example.org/slow", "publisher")
        with patch("stock_analysis.news.feeds.monotonic", side_effect=lambda: next(clock)), \
                httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200, stream=Drip()))) as client:
            _, status = collect_news([feed], now=NOW, since=NOW - timedelta(days=1), client=client, timeout=6)
        self.assertEqual(status["slow"], "timeout")

    def test_collection_deadline_skips_late_feeds(self):
        def handler(request):
            raise AssertionError("no request should start after the deadline")
        feeds = [Feed("late", "Late", "https://example.org/late", "publisher")]
        with httpx.Client(transport=httpx.MockTransport(handler)) as client:
            items, status = collect_news(feeds, now=NOW, since=NOW - timedelta(days=1), client=client,
                                         deadline=monotonic() - 1)
        self.assertEqual((items, status), ([], {"late": "timeout"}))
