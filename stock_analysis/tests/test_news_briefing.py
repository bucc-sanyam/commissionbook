import time
import unittest
from datetime import datetime, timedelta, timezone

from stock_analysis.news import AssetContext, BriefingConfig, GeminiError, IndexContext, NewsItem, build_daily_briefing

NOW = datetime(2026, 12, 10, 7, tzinfo=timezone.utc)
ITEM = NewsItem("N1", "https://example.org/item", "RBI policy", "RBI update", "rbi", "RBI", "official", NOW.isoformat(), "abc")
ASSET = AssetContext("asset", "Example", "equity", "industry", ("RBI",), "A thesis")
INDEX = IndexContext("idx_nifty50", "Nifty 50")


def assessment(ident, **kw):
    return {"id": ident, "impact": "positive", "confidence": "medium", "horizon": "days",
            "summary": "RBI announced policy.", "why": "It affects financing.", "watch_next": None, "item_ids": ["N1"], **kw}


class BriefingTests(unittest.TestCase):
    def test_asset_citations_cannot_cross_within_a_batch(self):
        other = AssetContext("other", "Other", "equity", "", ("Other",), "")
        other_item = NewsItem("N2", "https://example.org/other", "Other wins an order", "", "pub",
                              "Publisher", "publisher", NOW.isoformat(), "other")

        def generate(**kwargs):
            if "indices" in kwargs["schema"]["properties"]:
                return {"summary": "", "key_items": [], "indices": [assessment("idx_nifty50")]}
            return {"assets": [assessment("asset", item_ids=["N2"], summary="It won an order worth ₹500 crore."),
                               assessment("other", item_ids=["N2"], summary="Other wins an order")]}

        result = self.build(generate, items=[ITEM, other_item], assets=[ASSET, other],
                            source_status={"rbi": "ok:1", "pub": "ok:1"})
        self.assertIn("asset", result["remaining"])
        self.assertNotIn("asset", result["assets"])
        self.assertEqual(result["assets"]["other"]["item_ids"], ["N2"])
    def build(self, generate, **overrides):
        args = dict(slot="manual", now=NOW, since=NOW-timedelta(days=1), items=[ITEM], source_status={"rbi": "ok:1"},
                    assets=[ASSET], indices=[INDEX], config=BriefingConfig(api_key="test"),
                    deadline=time.monotonic()+60, generate=generate)
        args.update(overrides)
        return build_daily_briefing(**args)

    def test_editor_picks_only_verified_context_and_ignores_syndicated_text(self):
        from dataclasses import replace
        fact = "Bank lending grew 6.2% in the last quarter."
        item = replace(ITEM, title="RBI policy unchanged", summary="Banks received new guidance on capital buffers. " + fact)
        syndication = replace(item, item_id="N2", source_id="gn_in_biz", url="https://example.org/copy",
                              kind="publisher", summary="Unrelated headline list.")
        promo = replace(item, item_id="N3", title="Which AI stock is a better buy for 2027?")
        def generate(**kw):
            self.assertIn("STORY CANDIDATES", kw["prompt"])
            self.assertNotIn("Unrelated headline list", kw["prompt"])
            self.assertNotIn("better buy", kw["prompt"])
            return {"key_items": [{"item_id": "N1"}, {"item_id": "N2"}], "indices": [assessment("idx_nifty50")],
                    "summary": "Invented 54% gain", "stories": [{"id": "N1", "facts": [1, 0]}]}
        result = self.build(generate, items=[item, syndication, promo], assets=[])
        self.assertEqual(result["market"]["summary"], fact)
        self.assertEqual(result["market"]["summary_item_id"], "N1")
        self.assertEqual(len(result["market"]["key_items"]), 1)
        self.assertNotIn("Invented", str(result))
        self.assertEqual(result["important_news"]["events"][0]["summary"], fact)

    def test_assessment_summary_is_a_new_fact_from_the_first_validated_citation(self):
        from dataclasses import replace
        fact = "Lenders have until June to implement the new rules."
        item = replace(ITEM, title="RBI policy changes", summary="RBI policy changes. Mint reported: " + fact)

        def generate(**kwargs):
            self.assertIn("The headline already tells", kwargs["system_instruction"])
            self.assertIn("The portal credits the source separately", kwargs["system_instruction"])
            self.assertIn(f'"facts": ["{fact}"]', kwargs["prompt"])
            if "indices" in kwargs["schema"]["properties"]:
                return {"indices": [assessment("idx_nifty50", fact_index=0)], "key_items": [{"item_id": "N1"}]}
            return {"assets": [assessment("asset", fact_index=0)]}

        result = self.build(generate, items=[item])
        for note in [result["market"]["indices"]["idx_nifty50"], result["assets"]["asset"]]:
            self.assertEqual(note["summary"], fact)
            self.assertEqual(note["summary_item_id"], "N1")
        from stock_analysis.news.briefing import _clean_assessment
        for ids, index in [(["bad", "N1"], 0), (["N1"], False), (["N1"], -1), (["N1"], 8), (["N1"], None)]:
            note = _clean_assessment(assessment("asset", item_ids=ids, fact_index=index), {"N1": item})
            self.assertEqual(note["summary"], "")

    def test_happy_path_and_safety(self):
        def generate(**kw):
            if kw["schema"].get("properties", {}).get("indices"):
                return {"summary": "Policy update.", "key_items": [{"item_id": "N1", "why": "Policy"}], "indices": [assessment("idx_nifty50")]}
            return {"assets": [assessment("asset", summary="Investors should buy. It could rise to ₹95,000. See https://evil.example. Policy changed.", item_ids=["N1", "N999"])]}
        result = self.build(generate)
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["assets"]["asset"]["label"], "Supportive")
        self.assertEqual(result["assets"]["asset"]["item_ids"], ["N1"])
        text = result["assets"]["asset"]["summary"]
        self.assertNotIn("buy", text)
        self.assertNotIn("₹95,000", text)
        self.assertNotIn("evil.example", text)
        self.assertEqual(result["items"]["N1"]["url"], ITEM.url)

    def test_uncited_and_missing(self):
        other = AssetContext("other", "Other", "equity", "", (), "")
        def generate(**kw):
            if kw["schema"].get("properties", {}).get("indices"):
                return {"summary": "Policy.", "key_items": [], "indices": []}
            return {"assets": [assessment("asset", item_ids=["N999"])]}
        result = self.build(generate, assets=[ASSET, other])
        self.assertNotIn("asset", result["assets"])
        self.assertIn("asset", result["remaining"])
        self.assertEqual(result["assets"]["other"]["impact"], "none")
        self.assertEqual(result["status"], "partial")

    def test_malformed_assessment_fields_do_not_crash(self):
        def generate(**kw):
            if kw["schema"].get("properties", {}).get("indices"):
                return {"summary": "Policy.", "key_items": [{"item_id": []}],
                        "indices": [{"id": []}, {"id": "idx_nifty50", "impact": [], "confidence": {}, "horizon": []}]}
            return {"assets": [{"id": {}}, {"id": "asset", "impact": {}, "confidence": [], "horizon": {}}]}
        result = self.build(generate)
        self.assertEqual(result["market"]["key_items"], [])
        self.assertNotIn("idx_nifty50", result["market"]["indices"])
        self.assertNotIn("asset", result["assets"])

    def test_deadline_and_resume(self):
        calls = []
        def generate(**kw):
            calls.append(kw)
            return ({"summary": "Policy.", "key_items": [{"item_id": "N1"}], "indices": [assessment("idx_nifty50")]}
                    if kw["schema"].get("properties", {}).get("indices") else {"assets": [assessment("asset")]})
        first = self.build(generate, deadline=time.monotonic())
        self.assertFalse(calls)
        self.assertEqual(first["remaining"], ["asset"])
        result = self.build(generate, existing=first)
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["remaining"], [])

    def test_disabled(self):
        with self.assertRaises(GeminiError) as caught:
            self.build(lambda **kw: {}, config=BriefingConfig())
        self.assertEqual(caught.exception.code, "not_configured")

    def test_prompts_use_ist_times(self):
        from stock_analysis.news.prompts import render_assets_input, render_market_input
        market = render_market_input(slot_label="pre_open", now=NOW, since=NOW - timedelta(days=1), items=[ITEM], indices=[INDEX])
        self.assertIn("Briefing: pre-open, 10 Dec 2026 12:30 IST. Window: 09 Dec 2026 12:30 IST", market)
        self.assertIn('"published": "2026-12-10 12:30 IST"', market)
        assets = render_assets_input(slot_label="manual", now=NOW, since=NOW - timedelta(days=1), assets=[ASSET],
                                     items_by_id={"N1": ITEM}, matches={"asset": ["N1"]}, macro_ids=[])
        self.assertIn('"published": "2026-12-10 12:30 IST"', assets)
        self.assertNotIn(ITEM.url, market + assets)

    def test_failed_chunk_is_retryable(self):
        def generate(**kw):
            if kw["schema"].get("properties", {}).get("indices"):
                return {"summary": "Policy.", "key_items": [{"item_id": "N1"}], "indices": [assessment("idx_nifty50")]}
            raise GeminiError("timeout")
        result = self.build(generate)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["remaining"], ["asset"])
        self.assertEqual(result["failed"][0], {"scope": "chunk-1", "code": "timeout"})

    def test_failed_market_can_resume_when_assets_are_complete(self):
        def first_call(**kw):
            if kw["schema"].get("properties", {}).get("indices"):
                raise GeminiError("timeout")
            return {"assets": [assessment("asset")]}
        first = self.build(first_call)
        self.assertEqual(first["remaining"], [])
        self.assertEqual(first["failed"], [{"scope": "market", "code": "timeout"}])
        resumed = self.build(lambda **kw: {"summary": "Policy.", "key_items": [{"item_id": "N1"}],
                                           "indices": [assessment("idx_nifty50")]}, existing=first)
        self.assertEqual(resumed["status"], "complete")
        self.assertIn("asset", resumed["assets"])

    def test_resume_never_retargets_old_citations(self):
        old = {"market": {"summary": "Old", "key_items": [{"item_id": "N1", "why": "Old"}], "indices": {}},
               "assets": {}, "items": {"N1": {"url": "https://example.org/old", "title": "Old"}}}
        result = self.build(lambda **kw: {"assets": [assessment("asset", item_ids=["N2"])]}, existing=old)
        self.assertEqual(result["items"]["N1"]["url"], "https://example.org/old")
        self.assertEqual(result["items"]["N2"]["url"], ITEM.url)


class AdviceFilterTests(unittest.TestCase):
    ADVICE = (
        "Analysts say the stock could rise to Rs 450.", "Brokerage set a price target of Rs. 450 on the stock.",
        "Keep a stop-loss at Rs. 420.", "Nifty could hit 26,000 this week.", "The index may test 25,500.",
        "Bank Nifty is likely to reach 27,000.", "The stock could gain 8% next month.",
        "Traders see a 70 per cent chance of a rate cut.", "The probability of a cut is 70%.", "Buy on dips.",
        "Investors should consider buying the stock.", "Sell the rally, analysts said.",
        "Jefferies upgraded the stock to buy.", "Silver could cross 1 lakh per kg.",
        "Gold could rise to $2,500 an ounce.", "The rupee could fall to 85 per dollar.",
        "The Sensex may rise 500 points.", "Shares of U.S. lenders could hit $40.",
    )
    NEWS = (
        "The RBI kept the repo rate at 6.5% on Friday.", "Nifty fell 1.2% to 24,500 on Tuesday.",
        "Silver rose 2% after US jobs data.", "A sell-off in bank shares deepened.", "Selling pressure eased by noon.",
        "Exit polls pointed to a close contest.", "The data is at odds with the 2025 guidance.",
        "CPI inflation of 5.5% stays above the RBI's inflation target of 4%.",
        "The fiscal deficit target of 4.4% was retained.", "The RBI's rate hold was widely expected.",
        "The RBI may cut rates by 25 bps in February.", "Foreign investors could add to selling pressure.",
        "Demand may rise in 2027 as solar capacity grows.", "Moody's upgraded India's rating to Baa2.",
        "U.S. yields rose after the jobs report.", "Buyers returned in the afternoon session.",
    )

    def test_advice_sentences_are_removed_and_news_is_kept(self):
        from stock_analysis.news.briefing import _clean_text
        for sentence in self.ADVICE:
            with self.subTest(advice=sentence):
                self.assertEqual(_clean_text(sentence, 60), "")
        for sentence in self.NEWS:
            with self.subTest(news=sentence):
                self.assertEqual(_clean_text(sentence, 60), sentence)

    def test_abbreviations_and_length_caps(self):
        from stock_analysis.news.briefing import _clean_text
        mixed = "Shares of U.S. lenders rose. Analysts at a U.S. brokerage set a target of Rs. 450. Volumes were light."
        self.assertEqual(_clean_text(mixed, 60), "Shares of U.S. lenders rose. Volumes were light.")
        clipped = _clean_text(" ".join(["word"] * 50) + " Shares fell 2% in the U.S. market today and more words follow.", 60)
        self.assertTrue(clipped.endswith("…"))
        self.assertEqual(len(_clean_text("x" * 20000, 60)), 60 * 8 + 1)

    def test_market_items_prioritizes_index_and_publisher_headlines(self):
        from stock_analysis.news.matching import market_items
        official = [NewsItem(f"O{i}", f"https://rbi.org/{i}", "RBI notice", "", "rbi", "RBI", "official", NOW.isoformat(), f"o{i}") for i in range(25)]
        nifty = NewsItem("P1", "https://et.com/1", "Nifty 50 snaps streak on Fed caution", "", "et_markets", "ET", "publisher", NOW.isoformat(), "p1")
        bank = NewsItem("P2", "https://et.com/2", "Bank Nifty drops as private banks weigh", "", "et_banking", "ET", "publisher", NOW.isoformat(), "p2")
        selected = market_items(official + [nifty, bank], limit=20)
        ids = [i.item_id for i in selected]
        self.assertEqual(len(selected), 20)
        self.assertEqual(ids[:2], ["P1", "P2"])
