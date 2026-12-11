"""Tests for Portal Research JSON v2 import, validation, and view-model rendering."""
import io
import json
import os
import re
import tempfile
import unittest
from pathlib import Path

from portal.backend.story_importer import StoryImportError
from portal.backend.story_v2 import normalize_v2_story, parse_and_validate_v2
from portal.backend.story_view_model import build_imported_story_view_model
from portal.backend.web import create_app


def _make_commodity_v2() -> dict:
    return {
        "schema_version": 2,
        "asset": {
            "type": "commodity",
            "name": "TEST SILVER FUTURES",
            "venue": "MCX",
            "symbol": "SILVER",
            "instrument": "futures",
            "contract": "SILVER 05MAY2027",
            "currency": "INR",
            "quote_unit": "per 1 kg",
            "category": "Precious metals",
        },
        "research_as_of": "2026-12-09",
        "hook": "Synthetic test fixture for v2 commodity import.",
        "financials_through": None,
        "reporting_basis": "Exchange settlement",
        "kpis": [
            {"label": "Latest Settlement", "value": "₹92,500", "context": "2026-12-08 per 1 kg", "refs": ["S1"]},
        ],
        "sources": [
            {"id": "S1", "title": "MCX Silver", "publisher": "MCX", "url": "https://www.mcxindia.com/", "date": "2026-12-08"},
        ],
        "chapters": [
            {"id": "business", "short": "Instrument", "question": "What is it?", "answer": "A 30 kg silver futures contract.", "refs": ["S1"], "blocks": [{"type": "flow", "steps": [{"label": "Mine", "text": "Refined"}, {"label": "Exchange", "text": "Traded"}]}]},
            {"id": "demand", "short": "Balances", "question": "Supply & demand?", "answer": "Industrial demand leads.", "refs": ["S1"], "blocks": []},
            {"id": "drivers", "short": "Drivers", "question": "What moves it?", "answer": "FX and solar.", "refs": ["S1"], "blocks": [{"type": "drivers", "rows": [{"driver": "USD/INR", "reading": "84.5", "mechanism": "Import parity", "effect": "Supportive"}]}]},
            {"id": "contract", "short": "Contract", "question": "How does lot math work?", "answer": "30 kg per lot.", "refs": ["S1"], "blocks": []},
            {"id": "chart", "short": "Chart", "question": "Price history?", "answer": "Three observed settlements.", "refs": ["S1"], "blocks": []},
            {"id": "news", "short": "Events", "question": "Recent events?", "answer": "Solar demand rose.", "refs": ["S1"], "blocks": [{"type": "timeline", "events": [{"when": "Q4 2026", "date": "2026-12-01", "title": "Solar surge", "text": "Grid demand.", "refs": ["S1"]}]}]},
            {"id": "verdict", "short": "Verdict", "question": "Bull vs bear?", "answer": "Balanced.", "refs": ["S1"], "blocks": [{"type": "verdict", "optimism": ["Industrial use"], "caution": ["Rate hikes"], "scenarios": [{"case": "base", "text": "Range-bound"}], "watch": ["USD"]}]},
            {"id": "takeaways", "short": "Takeaways", "question": "Key points?", "answer": "Watch lot size.", "refs": ["S1"], "blocks": [{"type": "bullets", "items": ["30 kg lot"]}]},
            {"id": "outlook", "short": "Outlook", "question": "Near term?", "answer": "Sparse data.", "refs": ["S1"], "blocks": []},
        ],
        "datasets": {
            "balances": {
                "basis": "2026 global end-use demand in million troy oz",
                "refs": ["S1"],
                "rows": [
                    {"period": "2026", "geography": "Global", "group": "end-use demand", "measure": "Industrial", "value": 680, "unit": "million troy oz"},
                    {"period": "2026", "geography": "Global", "group": "end-use demand", "measure": "Jewelry", "value": 210, "unit": "million troy oz"},
                ],
            },
            "contract_spec": {
                "quote_quantity": 1,
                "lot_quantity": 30,
                "physical_unit": "kg",
                "currency": "INR",
                "effective_date": "2026-12-08",
                "refs": ["S1"],
            },
            "market": {
                "label": "MCX SILVER 05MAY2027",
                "venue": "MCX",
                "symbol": "SILVER",
                "instrument": "futures",
                "contract": "SILVER 05MAY2027",
                "currency": "INR",
                "quote_unit": "per 1 kg",
                "observation": "settlement",
                "frequency": "daily",
                "adjustment": "unadjusted",
                "is_proxy": False,
                "proxy_note": None,
                "refs": ["S1"],
                "points": [
                    {"date": "2026-12-02", "close": 90100},
                    {"date": "2026-12-04", "close": 91400},
                    {"date": "2026-12-08", "close": 92500},
                ],
            },
        },
    }


def _make_equity_v2() -> dict:
    return {
        "schema_version": 2,
        "asset": {
            "type": "equity",
            "name": "TEST POLYMERS LTD",
            "venue": "NSE",
            "symbol": "TESTPOLY",
            "instrument": "equity",
            "contract": None,
            "currency": "INR",
            "quote_unit": "per share",
            "category": "Specialty Chemicals",
        },
        "research_as_of": "2026-12-09",
        "hook": "Synthetic equity v2 fixture.",
        "financials_through": "FY2026",
        "reporting_basis": "Consolidated",
        "kpis": [
            {"label": "Latest Close", "value": "₹310", "context": "2026-12-08", "refs": ["S1"]},
        ],
        "sources": [
            {"id": "S1", "title": "Annual Report", "publisher": "NSE", "url": "https://www.nseindia.com/", "date": "2026-12-08"},
        ],
        "chapters": [
            {"id": cid, "short": cid.title(), "question": f"Question {cid}?", "answer": f"Answer {cid}.", "refs": ["S1"], "blocks": []}
            for cid in ["business", "growth", "profit", "cash", "valuation", "shareholding", "divergence", "chart", "news", "verdict", "takeaways", "outlook"]
        ],
        "datasets": {
            "annuals": {
                "basis": "Consolidated INR crore",
                "refs": ["S1"],
                "rows": [
                    {"year": "FY2024", "sales": 350, "operating_profit": 40, "net_profit": 25, "operating_cash_flow": 27},
                    {"year": "FY2025", "sales": 400, "operating_profit": 48, "net_profit": 30, "operating_cash_flow": 32},
                    {"year": "FY2026", "sales": 460, "operating_profit": 56, "net_profit": 36, "operating_cash_flow": 38},
                ],
            },
            "peers": {
                "basis": "TTM multiples as of 2026-12-08",
                "refs": ["S1"],
                "rows": [
                    {"role": "subject", "name": "Test Polymers", "symbol": "TESTPOLY", "pe": 22.0, "pb": 3.5, "sales_growth_pct": 15.0, "op_margin_pct": 12.2},
                    {"role": "peer", "name": "Peer A", "symbol": "PEERA", "pe": 25.0, "pb": 4.0, "sales_growth_pct": 12.0, "op_margin_pct": 11.0},
                ],
            },
            "ownership": {
                "basis": "Shareholding pattern %",
                "refs": ["S1"],
                "rows": [
                    {"quarter_end": "2026-06-30", "promoter_pct": 70.0, "fii_pct": 10.0, "dii_pct": 10.0, "retail_pct": 10.0},
                    {"quarter_end": "2026-09-30", "promoter_pct": 70.5, "fii_pct": 10.2, "dii_pct": 9.8, "retail_pct": 9.5},
                ],
            },
            "business_vs_price": {
                "basis": "Cumulative % change",
                "refs": ["S1"],
                "rows": [
                    {"horizon": "1Y", "financial_from": "FY2025", "financial_to": "FY2026", "price_from": "2025-12-08", "price_to": "2026-12-08", "sales_pct": 15.0, "profit_pct": 20.0, "price_pct": 18.0},
                ],
            },
        },
    }


class TestStoryV2Import(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        os.environ["ANALYSIS_STATE_PATH"] = str(Path(self.tmpdir.name) / "analysis_state.json")
        self.app = create_app({
            "TESTING": True,
            "BACKEND_MODE": "local",
            "DATABASE": str(Path(self.tmpdir.name) / "test.db"),
            "SECRET_KEY": "s" * 48,
            "ADMIN_PASSWORD": "sample-admin-test-password",
            "ADMIN_PASSWORD_HASH": "",
        })
        self.client = self.app.test_client()

    def tearDown(self):
        os.environ.pop("ANALYSIS_STATE_PATH", None)
        self.tmpdir.cleanup()

    def _login_admin(self) -> str:
        r = self.client.get("/login")
        m = re.search(r'name="csrf_token" value="([^"]+)"', r.get_data(as_text=True))
        self.client.post("/login", data={"csrf_token": m.group(1), "login_type": "admin", "password": "sample-admin-test-password"})
        r2 = self.client.get("/analysis/import")
        return re.search(r'name="csrf_token" value="([^"]+)"', r2.get_data(as_text=True)).group(1)

    def test_commodity_v2_validation_and_view_model(self):
        doc = _make_commodity_v2()
        parsed = normalize_v2_story(parse_and_validate_v2("TEST SILVER FUTURES", json.dumps(doc)))
        vm = build_imported_story_view_model(parsed, parsed["asset_id"])
        self.assertEqual(vm["market"]["sessions"], 3)
        self.assertEqual(len(vm["market"]["series"]["time"]), 3)
        self.assertEqual(vm["market"]["series"]["close"], [90100, 91400, 92500])
        self.assertFalse(vm["outlook"]["available"])
        self.assertEqual(vm["story"]["contract_spec"]["lot_quantity"], 30)
        self.assertEqual(len(vm["research"]["sources"]), 1)

    def test_equity_v2_datasets_and_outlook_unavailable_without_market(self):
        doc = _make_equity_v2()
        parsed = normalize_v2_story(parse_and_validate_v2("TEST POLYMERS LTD", json.dumps(doc)))
        vm = build_imported_story_view_model(parsed, parsed["asset_id"])
        self.assertIsNone(vm["market"])
        self.assertIsNone(vm["outlook"])
        self.assertIsNotNone(vm["fundamentals"])
        self.assertIsNotNone(vm["peer_valuation"])
        self.assertIsNotNone(vm["shareholding"])
        self.assertIsNotNone(vm["divergence"])

    def test_strict_json_errors(self):
        with self.assertRaises(StoryImportError):
            parse_and_validate_v2("X", '{"a": 1, "a": 2}')
        with self.assertRaises(StoryImportError):
            parse_and_validate_v2("X", '{"a": NaN}')
        with self.assertRaises(StoryImportError):
            parse_and_validate_v2("X", '{bad json')

    def test_file_upload_bom_and_preview_publish(self):
        csrf = self._login_admin()
        doc = _make_commodity_v2()
        bom_bytes = ("\ufeff" + json.dumps(doc)).encode("utf-8")
        pub = self.client.post(
            "/analysis/import",
            data={
                "csrf_token": csrf,
                "stock_name": "TEST SILVER FUTURES",
                "raw_markdown": "",
                "json_file": (io.BytesIO(bom_bytes), "silver.json"),
                "action": "publish",
            },
            content_type="multipart/form-data",
            follow_redirects=True,
        )
        self.assertEqual(pub.status_code, 200)
        self.assertIn("TEST SILVER FUTURES", pub.get_data(as_text=True))

        # Toolbar markup
        lib = self.client.get("/analysis")
        lib_html = lib.get_data(as_text=True)
        self.assertIn('id="library-search"', lib_html)
        self.assertIn('data-filter="all" aria-pressed="true"', lib_html)
        self.assertIn('data-filter="equity" aria-pressed="false"', lib_html)
        self.assertIn('data-filter="commodity" aria-pressed="false"', lib_html)

        # Delete story
        asset_id = normalize_v2_story(doc)["asset_id"]
        del_resp = self.client.post(
            f"/analysis/{asset_id}/delete",
            data={"csrf_token": csrf},
            follow_redirects=True,
        )
        self.assertEqual(del_resp.status_code, 200)
        self.assertEqual(self.client.get(f"/analysis/{asset_id}").status_code, 404)

    def test_markdown_wrapped_source_urls_are_unwrapped_and_unsafe_rejected(self):
        doc = _make_commodity_v2()
        doc["sources"][0]["url"] = "[https://example.com/report.pdf](https://example.com/report.pdf)"
        parsed = parse_and_validate_v2(doc["asset"]["name"], json.dumps(doc))
        self.assertEqual(parsed["sources"][0]["url"], "https://example.com/report.pdf")

        bad = _make_commodity_v2()
        bad["sources"][0]["url"] = "[click](javascript:alert(1))"
        with self.assertRaises(StoryImportError):
            parse_and_validate_v2(bad["asset"]["name"], json.dumps(bad))

    def test_fenced_json_with_preamble_or_tight_closing_fence(self):
        doc = _make_commodity_v2()
        payload = f"Here is the JSON:\n```json\n{json.dumps(doc)}```"
        parsed = parse_and_validate_v2(doc["asset"]["name"], payload)
        self.assertEqual(parsed["asset"]["name"], doc["asset"]["name"])

    def test_source_date_after_research_as_of_rejected(self):
        doc = _make_commodity_v2()
        doc["research_as_of"] = "2026-12-09"
        doc["sources"][0]["date"] = "2026-12-10"
        with self.assertRaises(StoryImportError) as ctx:
            parse_and_validate_v2(doc["asset"]["name"], json.dumps(doc))
        self.assertIn("research_as_of", str(ctx.exception))
