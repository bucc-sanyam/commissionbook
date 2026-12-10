"""Tests for the additive v2.1 fields: tracking, event label/affects, scenario name."""
import copy
import importlib.util
import json
import unittest
from pathlib import Path

from portal.backend.story_importer import StoryImportError
from portal.backend.story_v2 import normalize_v2_story, parse_and_validate_v2
from test_story_v2_import import _make_commodity_v2, _make_equity_v2


def silver_v21() -> dict:
    doc = _make_commodity_v2()
    doc["tracking"] = {
        "price_feed": {
            "symbol": "SILVERBEES.NS",
            "label": "NSE: SILVERBEES (proxy)",
            "unit": "\u20b9 / ETF unit",
            "is_proxy": True,
            "proxy_note": (
                "Nippon India Silver ETF (SILVERBEES) stands in for the Indian silver price. "
                "Its units, costs and trading hours differ from MCX SILVER futures, which are quoted per kg."
            ),
        },
        "news_keywords": ["silver price", "MCX silver", "COMEX silver"],
    }
    doc["chapters"][5]["blocks"][0]["events"][0]["label"] = "Solar"
    doc["chapters"][5]["blocks"][0]["events"][0]["affects"] = ["demand", "drivers"]
    verdict = doc["chapters"][6]["blocks"][0]
    names = {"base": "Range", "bull": "Solar boom", "bear": "Strong dollar"}
    verdict["scenarios"] = [
        {"case": c, "text": t, "name": n}
        for c, t, n in (("base", "Range-bound", names["base"]), ("bull", "Demand up", names["bull"]), ("bear", "Rates up", names["bear"]))
    ]
    return doc


def equity_v21() -> dict:
    doc = _make_equity_v2()
    doc["tracking"] = {
        "price_feed": {
            "symbol": doc["asset"]["symbol"] + ".NS",
            "label": f"NSE: {doc['asset']['symbol']}",
            "unit": "\u20b9 / share",
            "is_proxy": False,
            "proxy_note": None,
        },
        "news_keywords": [doc["asset"]["name"], doc["asset"]["symbol"]],
    }
    return doc


def _validate(doc: dict) -> dict:
    return parse_and_validate_v2(doc["asset"]["name"], json.dumps(doc))


class TestStoryV21(unittest.TestCase):
    def test_v2_fixtures_still_validate_without_tracking(self):
        for doc in (_make_commodity_v2(), _make_equity_v2()):
            parsed = _validate(doc)
            normalised = normalize_v2_story(parsed, doc["asset"]["name"])
            self.assertIsNone(normalised["tracking"])

    def test_silver_v21_validates_and_normalises(self):
        doc = silver_v21()
        parsed = _validate(doc)
        normalised = normalize_v2_story(parsed, doc["asset"]["name"])
        self.assertEqual(normalised["tracking"], doc["tracking"])
        event = next(
            b for ch in normalised["chapters"] if ch["id"] == "news"
            for b in ch["blocks"] if b.get("type") == "timeline"
        )["events"][0]
        self.assertEqual(event["label"], "Solar")
        self.assertEqual(event["affects"], ["demand", "drivers"])
        verdict = next(
            b for ch in normalised["chapters"] if ch["id"] == "verdict"
            for b in ch["blocks"] if b.get("type") == "verdict"
        )
        self.assertEqual({s["case"]: s["name"] for s in verdict["scenarios"]},
                         {"base": "Range", "bull": "Solar boom", "bear": "Strong dollar"})

    def test_equity_with_matching_feed_validates(self):
        _validate(equity_v21())

    def test_symbol_format_rejected(self):
        for bad in ("SILVER", "silverbees.ns", "^NSEI"):
            doc = silver_v21()
            doc["tracking"]["price_feed"]["symbol"] = bad
            with self.assertRaises(StoryImportError) as ctx:
                _validate(doc)
            self.assertIn("tracking.price_feed.symbol", str(ctx.exception))

    def test_proxy_note_rules(self):
        doc = silver_v21()
        doc["tracking"]["price_feed"]["proxy_note"] = None
        with self.assertRaises(StoryImportError) as ctx:
            _validate(doc)
        self.assertIn("tracking.price_feed.proxy_note", str(ctx.exception))

        eq = equity_v21()
        eq["tracking"]["price_feed"]["proxy_note"] = "should be null"
        with self.assertRaises(StoryImportError) as ctx:
            _validate(eq)
        self.assertIn("tracking.price_feed.proxy_note", str(ctx.exception))

    def test_equity_feed_rules(self):
        for mutate, needle in (
            (lambda d: d["tracking"]["price_feed"].__setitem__("is_proxy", True), "must be false for an equity"),
            (lambda d: d["tracking"]["price_feed"].__setitem__("symbol", "OTHER.NS"), "must equal asset.symbol"),
            (lambda d: d["tracking"]["price_feed"].__setitem__("symbol", "TESTPOLY.BO"), "uses the .NS suffix"),
        ):
            doc = equity_v21()
            mutate(doc)
            with self.assertRaises(StoryImportError) as ctx:
                _validate(doc)
            self.assertIn("tracking.price_feed", str(ctx.exception))

    def test_commodity_futures_never_self_quoted(self):
        doc = silver_v21()
        feed = doc["tracking"]["price_feed"]
        feed["symbol"] = "SILVER.NS"
        feed["is_proxy"] = False
        feed["proxy_note"] = None
        with self.assertRaises(StoryImportError) as ctx:
            _validate(doc)
        self.assertIn("tracking.price_feed.is_proxy", str(ctx.exception))

    def test_commodity_etf_self_feed_is_not_a_proxy(self):
        # A commodity fixture is shaped like futures (9 chapters incl. contract), so use a minimal ETF document.
        doc = {
            "schema_version": 2,
            "asset": {
                "type": "commodity", "name": "TEST GOLD ETF", "venue": "NSE", "symbol": "GOLDBEES",
                "instrument": "etf", "contract": None, "currency": "INR",
                "quote_unit": "per unit", "category": "Precious metals",
            },
            "research_as_of": "2026-12-09",
            "hook": "ETF self-feed fixture.",
            "financials_through": None,
            "reporting_basis": None,
            "kpis": [{"label": "Close", "value": "\u20b97,500", "context": "2026-12-08", "refs": ["S1"]}],
            "sources": [
                {"id": "S1", "title": "ETF factsheet", "publisher": "Issuer",
                 "url": "https://example.org/factsheet.pdf", "date": "2026-12-08"},
            ],
            "chapters": [
                {"id": cid, "short": cid.title(), "question": f"Question {cid}?", "answer": f"Answer {cid}.",
                 "refs": ["S1"], "blocks": []}
                for cid in ["business", "demand", "drivers", "contract", "chart", "news", "verdict", "takeaways", "outlook"]
            ],
            "datasets": {},
        }
        doc["tracking"] = {
            "price_feed": {
                "symbol": "GOLDBEES.NS", "label": "NSE: GOLDBEES", "unit": "\u20b9 / unit",
                "is_proxy": False, "proxy_note": None,
            },
            "news_keywords": ["gold ETF"],
        }
        doc["tracking"] = {
            "price_feed": {
                "symbol": "GOLDBEES.NS", "label": "NSE: GOLDBEES", "unit": "\u20b9 / unit",
                "is_proxy": False, "proxy_note": None,
            },
            "news_keywords": ["gold ETF"],
        }
        _validate(doc)

    def test_tracking_shape_and_keyword_errors(self):
        cases = [
            (lambda d: d["tracking"].__setitem__("extra", 1), "tracking: must have exact keys"),
            (lambda d: d["tracking"]["news_keywords"].clear(), "1 to 6 phrases"),
            (lambda d: d["tracking"]["news_keywords"].extend(["x", "y", "z", "w"]), "1 to 6 phrases"),
            (lambda d: d["tracking"]["news_keywords"].append("silver price"), "duplicate phrase"),
            (lambda d: d["tracking"]["news_keywords"].append("x" * 61), "characters"),
        ]
        for mutate, needle in cases:
            doc = silver_v21()
            mutate(doc)
            with self.assertRaises(StoryImportError) as ctx:
                _validate(doc)
            self.assertIn(needle, str(ctx.exception))

    def test_event_and_scenario_errors(self):
        doc = silver_v21()
        doc["chapters"][5]["blocks"][0]["events"][0]["affects"] = ["nope"]
        with self.assertRaises(StoryImportError) as ctx:
            _validate(doc)
        self.assertIn("unknown chapter ID", str(ctx.exception))

        doc = silver_v21()
        doc["chapters"][5]["blocks"][0]["events"][0]["label"] = "x" * 13
        with self.assertRaises(StoryImportError) as ctx:
            _validate(doc)
        self.assertIn(".label", str(ctx.exception))

        doc = silver_v21()
        doc["chapters"][6]["blocks"][0]["scenarios"][0]["name"] = ""
        with self.assertRaises(StoryImportError) as ctx:
            _validate(doc)
        self.assertIn(".name", str(ctx.exception))

        doc = silver_v21()
        doc["chapters"][6]["blocks"][0]["scenarios"][0]["odds"] = "50%"
        with self.assertRaises(StoryImportError) as ctx:
            _validate(doc)
        self.assertIn("case and text", str(ctx.exception))

    def test_unrelated_event_extra_key_still_accepted(self):
        doc = silver_v21()
        doc["chapters"][5]["blocks"][0]["events"][0]["impact"] = "x"
        parsed = _validate(doc)
        self.assertEqual(parsed["chapters"][5]["blocks"][0]["events"][0]["impact"], "x")

    def test_schema_copies_match(self):
        repo = Path(__file__).resolve().parents[2]
        backend = (repo / "portal" / "backend" / "story-v2.1.schema.json").read_bytes()
        plans = (repo / "portal" / "plans" / "stock-story-import" / "story-v2.1.schema.json").read_bytes()
        self.assertEqual(backend, plans)

    @unittest.skipUnless(importlib.util.find_spec("jsonschema"), "jsonschema not installed")
    def test_reference_schema_accepts_silver_v21(self):
        import jsonschema

        repo = Path(__file__).resolve().parents[2]
        schema = json.loads((repo / "portal" / "backend" / "story-v2.1.schema.json").read_text(encoding="utf-8"))
        jsonschema.validate(silver_v21(), schema)


if __name__ == "__main__":
    unittest.main()
