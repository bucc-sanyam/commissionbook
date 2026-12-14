import unittest

from stock_analysis.news.briefing import _clean_text
from stock_analysis.news.important import build_important_news
from stock_analysis.news.models import NewsItem


class ImportantNewsTests(unittest.TestCase):
    def test_deduplicates_article_sources_and_keeps_technology_without_a_ticker(self):
        common = "Government approves the new semiconductor campus"
        items = [
            NewsItem("N1", "https://example.com/chips", common, "Construction begins in January.",
                     "bbc_technology", "BBC", "publisher", "2026-12-14T04:00:00+00:00", "a"),
            NewsItem("N2", "https://example.org/chips", common, "The campus will also host chip testing.",
                     "techcrunch", "TechCrunch", "publisher", "2026-12-14T04:15:00+00:00", "b"),
        ]
        result = build_important_news(items, {"techcrunch": "ok:2", "bbc_technology": "ok:1"}, set(), _clean_text)
        event, = result["events"]
        self.assertEqual(event["category"], "technology")
        self.assertEqual(set(event["item_ids"]), {"N1", "N2"})
        self.assertEqual(event["published_at"], items[0].published_at)
        self.assertEqual(len(event["report"]), 2)
        self.assertEqual(result["coverage"], {"technology": "complete", "markets": "unavailable"})
