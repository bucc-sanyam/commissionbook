import unittest

from stock_analysis.news.briefing import _clean_text
from stock_analysis.news.important import build_important_news
from stock_analysis.news.models import NewsItem


class ImportantNewsTests(unittest.TestCase):
    def test_missing_context_never_turns_into_a_syndicated_headline_list(self):
        from stock_analysis.news.editorial import distinct_facts
        title = "Asia stocks rise as chipmakers rebound; AI concerns remain"
        paragraphs = [
            {"publisher": "Investing.com", "text": title + " Investing.com Global stocks rise before the meeting."},
            {"publisher": "BusinessLine", "text": "Business Line reported that " + title + "."},
            {"publisher": "Mint", "text": "Mint reported: " + title + " in trading today."},
            {"publisher": "Investing.com", "source_id": "gn_in_biz", "text": "Unrelated basket of articles."},
        ]
        self.assertEqual(distinct_facts(title, paragraphs), [])

    def test_preserve_actual_detail_and_company_reporting(self):
        from stock_analysis.news.editorial import distinct_facts, headline
        title = "India-US trade deal: Tariff changes announced"
        fact = "Exporters have until June to apply for exemptions."
        for prefix in ("India-US trade deal: ", title + " — ", "Mint reported: ",
                       "Business Line reported that ", "Mint reported "):
            with self.subTest(prefix=prefix):
                result = distinct_facts(title, [{"text": prefix + fact, "publisher": "BusinessLine"}])
                self.assertEqual([part["text"] for part in result], [fact])
        self.assertEqual(headline("Infosys reported quarterly earnings.", "Mint"), "Infosys reported quarterly earnings.")
        self.assertEqual(headline("BusinessLine reported that orders rose."), "Orders rose.")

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
        self.assertEqual(result["coverage"], {"india": "unavailable", "world": "unavailable",
                                             "markets": "unavailable", "technology": "complete"})

    def test_repeated_coverage_is_distinguished_from_a_new_fact(self):
        from dataclasses import replace
        item = NewsItem("N1", "https://example.org/index", "Nifty falls 2%",
                        "The Nifty fell 2 per cent. Banking shares accounted for half the decline.",
                        "mint_markets", "Mint", "publisher", "2026-12-14T05:30:00+00:00", "a")

        def build(record, previous=()):
            return build_important_news([record], {}, set(), _clean_text, previous)["events"][0]

        original = build(item)
        self.assertEqual(original["summary"], "Banking shares accounted for half the decline.")
        self.assertTrue(build(item, [original])["already_covered"])
        revised = build(replace(item, summary=item.summary + " Energy stocks recovered after lunch."), [original])
        self.assertFalse(revised["already_covered"])
        self.assertEqual(revised["summary"], "Energy stocks recovered after lunch.")
        self.assertFalse(build(replace(item, title="Nifty falls 3%"), [original])["already_covered"])

    def test_editorial_choices_are_scoped_and_only_complete_extra_sentences_render(self):
        from stock_analysis.news.editorial import distinct_facts, headline, same_event, select_stories
        title = headline("Sensex today | Stock Market Live: Sensex, Nifty reverse opening gains")
        self.assertEqual(title, "Sensex, Nifty reverse opening gains")
        self.assertEqual(headline("Nifty banks fall 2%. Opportunity to buy?"), "Nifty banks fall 2%")
        self.assertFalse(same_event("India Nifty index at +2% on policy change", "India Nifty index at -2% on policy change"))
        first = "Banks led losses after the announcement."
        second = "Twelve stocks finished higher."
        facts = distinct_facts(title, [
            {"text": title + ". " + first + " " + second + " The panel will…", "publisher": "A"},
            {"text": "These are unrelated links from another publication.", "publisher": "Google News India Business"},
            {"text": first, "publisher": "B"}])
        self.assertEqual([row["text"] for row in facts], [first, second])
        events = [{"item_ids": ["N1"], "report": facts, "priority": 1}]
        select_stories(events, [{"id": "N99", "facts": [0]}, {"id": "N1", "facts": [-1, "invented"]}])
        self.assertEqual(events[0]["report"], facts)
        select_stories(events, [{"id": "N1", "facts": [1, 1]}])
        self.assertEqual(events[0]["summary"], second)
        self.assertEqual(len(events[0]["report"]), 1)

    def test_passing_tech_mentions_do_not_recategorize_markets(self):
        item = NewsItem("N1", "https://example.org/rupee", "Rupee rises after RBI decision",
                        "Demand for AI chips supported growth.", "et_markets", "ET", "publisher",
                        "2026-12-14T05:30:00+00:00", "a")
        self.assertEqual(build_important_news([item], {}, set(), _clean_text)["events"][0]["category"], "markets")

    def test_periodless_summaries_quotes_months_boilerplate_and_tech_funding(self):
        from stock_analysis.news.editorial import distinct_facts, same_event, select_stories
        from stock_analysis.news.matching import important_candidates

        title = "India and US conclude first phase of bilateral trade agreement"
        periodless = "India and the U.S. announced a substantial conclusion of negotiations for the bilateral trade pact aimed at doubling trade by 2030"
        quoted = '"The tariff framework gives exporters clarity through Dec. 31."'
        wire = "G20-SUMMIT/TRADE (PIX):" + title
        live = "This live blog is now closed."
        facts = distinct_facts(title, [
            {"publisher": "The Hindu", "text": f"{wire}. {periodless}"},
            {"publisher": "Mint", "text": f"{live} {quoted}"},
        ])
        self.assertEqual([row["text"] for row in facts], [periodless + ".", quoted])
        self.assertTrue(same_event(
            "Israel's new cabinet approves inquiry into 7 October 2023 attack",
            "Israel’s new government approves inquiry into 7 October 2023 attacks",
        ))
        events = [{"item_ids": ["N1"], "category": "india", "report": facts + [{"text": "Third concrete detail."}], "priority": 1}]
        select_stories(events, [{"id": "N1", "facts": [0, 1, 2]}])
        self.assertEqual(len(events[0]["report"]), 3)

        items = [
            NewsItem("T1", "https://example.org/t1", "OpenAI raises $10B to expand compute", "Funding builds new AI clusters.",
                     "techcrunch", "TechCrunch", "publisher", "2026-12-14T06:00:00+00:00", "t1"),
            NewsItem("T2", "https://example.org/t2", "TCS shares rise 3% ahead of Q3 results", "Stock climbs on buying.",
                     "et_tech", "ET Tech", "publisher", "2026-12-14T06:00:00+00:00", "t2"),
            NewsItem("I1", "https://example.org/i1", "Parliament passes national infrastructure bill", "The bill accelerates highway funding.",
                     "the_hindu_india", "The Hindu", "publisher", "2026-12-14T06:00:00+00:00", "i1"),
            NewsItem("W1", "https://example.org/w1", "European leaders debate security guarantees at summit", "Talks focused on energy and defence.",
                     "france24_world", "France 24", "publisher", "2026-12-14T06:00:00+00:00", "w1"),
        ]
        cands = important_candidates(items, set())
        self.assertEqual([i.item_id for _, i in cands["technology"]], ["T1"])
        self.assertEqual([i.item_id for _, i in cands["india"]], ["I1"])
        self.assertEqual([i.item_id for _, i in cands["world"]], ["W1"])
