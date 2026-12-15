"""Phase 02: imported stories use the curated price feed pipeline. Phase 03 adds rendering tests here."""
import io
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from werkzeug.security import generate_password_hash

import copy

from portal.backend.web import create_app
from portal.backend.story_v2 import normalize_v2_story, parse_and_validate_v2
from test_research_stories import synthetic_candles
from test_story_v21 import silver_v21
from test_story_v2_import import _make_commodity_v2, _make_equity_v2


class StoryParityFeedTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = create_app({
            "TESTING": True, "PRODUCTION": False, "BACKEND_MODE": "local",
            "DATABASE": str(Path(directory.name) / "test.sqlite"),
            "SECRET_KEY": "parity-test-only-secret", "CRON_SECRET": "parity-cron-secret",
            "ADMIN_PASSWORD": "sample-admin-test-password", "ADMIN_PASSWORD_HASH": "",
        })
        self.client = self.app.test_client()

    def _token(self, path="/login"):
        page = self.client.get(path, follow_redirects=True).get_data(as_text=True)
        m = re.search(r'name="csrf-token" content="([^"]+)"', page) or \
            re.search(r'name="csrf_token" value="([^"]+)"', page)
        return m.group(1)

    def _login_admin(self):
        self.client.post("/login", data={"csrf_token": self._token(), "login_type": "admin",
                                         "password": "sample-admin-test-password"})

    def _login_client(self):
        from portal.backend.database import get_db
        with self.app.app_context():
            get_db().execute("INSERT INTO clients(name,username,password_hash,password_changed) VALUES (?,?,?,1)",
                             ("Example client", "example", generate_password_hash("sample-client-password")))
            get_db().commit()
        # /login redirects when a session already exists, so sign out first.
        # /logout is a CSRF-checked POST: use the token from the page we came from.
        self.client.post("/logout", data={"csrf_token": self._token("/analysis")})
        self.client.post("/login", data={"csrf_token": self._token(), "login_type": "client",
                                         "identifier": "@example", "client_password": "sample-client-password"})

    def _enable_client_access(self):
        from portal.backend.database import get_db
        with self.app.app_context():
            get_db().execute("INSERT INTO settings(key,value) VALUES ('analysis_client_access','on') "
                             "ON CONFLICT(key) DO UPDATE SET value='on'")
            get_db().commit()

    def _publish_silver(self, doc=None):
        """Publish the Silver v2.1 fixture through /analysis/import with patched candles."""
        from portal.backend.story_v2 import normalize_v2_story, parse_and_validate_v2
        self._login_admin()
        doc = doc or silver_v21()
        csrf = self._token("/analysis/import")
        response = self.client.post(
            "/analysis/import",
            data={
                "csrf_token": csrf,
                "stock_name": doc["asset"]["name"],
                "raw_markdown": "",
                "json_file": (io.BytesIO(json.dumps(doc).encode("utf-8")), "silver.json"),
                "action": "publish",
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 302)
        asset_id = normalize_v2_story(parse_and_validate_v2(doc["asset"]["name"], json.dumps(doc)))["asset_id"]
        return asset_id

    def test_derive_feed_symbol(self):
        from portal.backend.analysis_market import derive_feed_symbol
        self.assertEqual(derive_feed_symbol("NSE: BLSPOLY"), "BLSPOLY.NS")
        self.assertEqual(derive_feed_symbol("BSE: 543210"), "543210.BO")
        self.assertIsNone(derive_feed_symbol("MCX: SILVER"))
        self.assertIsNone(derive_feed_symbol(""))
        self.assertIsNone(derive_feed_symbol(None))

    def test_market_config_for(self):
        from portal.backend.analysis_market import market_config_for
        curated = market_config_for("eq_bls_polymers")
        self.assertEqual(curated["origin"], "curated")
        self.assertEqual(curated["symbol"], "BLSPOLY.NS")

        eq = {"format": "v2", "asset_type": "equity", "currency": "INR",
              "listing": "NSE: TESTPOLY", "stock_name": "TEST POLYMERS LTD"}
        derived = market_config_for("not-a-curated-id", eq)
        self.assertEqual(derived["origin"], "derived")
        self.assertEqual(derived["symbol"], "TESTPOLY.NS")
        self.assertFalse(derived["is_proxy"])

        silver = silver_v21()
        from portal.backend.story_v2 import normalize_v2_story, parse_and_validate_v2
        parsed = normalize_v2_story(parse_and_validate_v2(silver["asset"]["name"], json.dumps(silver)))
        config = market_config_for(parsed["asset_id"], parsed)
        self.assertEqual(config["origin"], "tracking")
        self.assertEqual(config["symbol"], "SILVERBEES.NS")
        self.assertTrue(config["is_proxy"])

        no_tracking = {"format": "v2", "asset_type": "commodity", "currency": "INR",
                       "listing": "MCX: SILVER", "stock_name": "TEST SILVER FUTURES"}
        self.assertIsNone(market_config_for("cmd-x", no_tracking))

        null_feed = {"format": "v2", "asset_type": "commodity", "currency": "INR",
                     "listing": "MCX: SILVER", "stock_name": "TEST SILVER FUTURES",
                     "tracking": {"price_feed": None, "news_keywords": ["silver"]}}
        self.assertIsNone(market_config_for("cmd-x", null_feed))

    def test_publish_silver_saves_feed_snapshot(self):
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles()):
            asset_id = self._publish_silver()
        snapshot = None
        from portal.backend import analysis_repository as repo
        with self.app.app_context():
            snapshot = repo.get_market_snapshot(asset_id)
        self.assertIsNotNone(snapshot)
        self.assertEqual(snapshot["symbol"], "SILVERBEES.NS")
        self.assertEqual(snapshot["source_kind"], "feed")

    def test_briefing_context_uses_silver_readings_and_proxy_close(self):
        from portal.backend.daily_briefing import asset_contexts
        doc = silver_v21()
        rows = next(b for chapter in doc["chapters"] for b in chapter["blocks"] if b["type"] == "drivers")["rows"]
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles()):
            asset_id = self._publish_silver(doc)
        with self.app.app_context():
            context = next(a for a in asset_contexts() if a.asset_id == asset_id)
        self.assertIn(f"{rows[0]['driver']}: {rows[0]['reading']}", context.drivers)
        self.assertEqual(context.keywords, tuple(doc["tracking"]["news_keywords"]))
        self.assertIn("SILVERBEES", context.price_note)
        self.assertIn("proxy", context.price_note)

    def test_publish_still_saves_when_feed_raises(self):
        self._login_admin()
        with patch("portal.backend.analysis_market.fetch_stock_candles", side_effect=ValueError("no history")):
            response = self.client.post(
                "/analysis/import",
                data={
                    "csrf_token": self._token("/analysis/import"),
                    "stock_name": silver_v21()["asset"]["name"],
                    "raw_markdown": "",
                    "json_file": (io.BytesIO(json.dumps(silver_v21()).encode("utf-8")), "silver.json"),
                    "action": "publish",
                },
                content_type="multipart/form-data",
            )
        self.assertEqual(response.status_code, 302)
        page = self.client.get(response.headers["Location"])
        self.assertIn("Its price chart will appear after the next market refresh.", page.text)

    def test_admin_refresh_market_on_imported_silver(self):
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles()):
            asset_id = self._publish_silver()
        token = self._token(f"/analysis/{asset_id}")
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles(120)):
            response = self.client.post(f"/analysis/admin/assets/{asset_id}/refresh-market", data={"csrf_token": token})
        self.assertEqual(response.status_code, 302)
        self.client.post(f"/analysis/admin/review/market/{asset_id}/approve",
                         data={"csrf_token": self._token("/analysis/admin/review")})
        from portal.backend import analysis_repository as repo
        with self.app.app_context():
            snapshot = repo.get_market_snapshot(asset_id)
        self.assertGreaterEqual(len(snapshot["series"]["close"]), 119)

    def test_client_cannot_refresh_imported_market(self):
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles()):
            asset_id = self._publish_silver()
        self._login_client()
        self._enable_client_access()
        token = self._token("/analysis")
        response = self.client.post(f"/analysis/admin/assets/{asset_id}/refresh-market", data={"csrf_token": token})
        self.assertEqual(response.status_code, 403)

    def test_daily_update_refreshes_imported_and_skips_untracked(self):
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles()), \
                patch("stock_analysis.providers.public_data.discover_news", return_value=[]):
            asset_id = self._publish_silver()
            response = self.client.post("/analysis/api/daily-update", headers={"Authorization": "Bearer parity-cron-secret"})
        body = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertIn(asset_id, body["market_refreshed"])
        self.assertIn("cmd_mcx_gold", body["market_refreshed"])

    def test_edit_changes_feed_symbol_and_old_snapshot_is_ignored(self):
        from portal.backend.story_v2 import normalize_v2_story, parse_and_validate_v2
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles()):
            asset_id = self._publish_silver()
        doc = silver_v21()
        doc["tracking"]["price_feed"]["symbol"] = "GOLDBEES.NS"
        doc["tracking"]["price_feed"]["label"] = "NSE: GOLDBEES (proxy)"
        csrf = self._token(f"/analysis/{asset_id}/edit")
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles(150)):
            response = self.client.post(
                f"/analysis/{asset_id}/edit",
                data={
                    "csrf_token": csrf,
                    "stock_name": doc["asset"]["name"],
                    "raw_markdown": "",
                    "json_file": (io.BytesIO(json.dumps(doc).encode("utf-8")), "silver.json"),
                    "action": "publish",
                },
                content_type="multipart/form-data",
            )
        self.assertEqual(response.status_code, 302)
        # The quiet refresh on edit updated the snapshot to GOLDBEES.
        from portal.backend import analysis_repository as repo
        with self.app.app_context():
            snapshot = repo.get_market_snapshot(asset_id)
        self.assertEqual(snapshot["symbol"], "GOLDBEES.NS")

    def test_delete_removes_snapshot(self):
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles()):
            asset_id = self._publish_silver()
        from portal.backend import analysis_repository as repo
        with self.app.app_context():
            self.assertIsNotNone(repo.get_market_snapshot(asset_id))
        csrf = self._token(f"/analysis/{asset_id}")
        response = self.client.post(f"/analysis/{asset_id}/delete", data={"csrf_token": csrf})
        self.assertEqual(response.status_code, 302)
        with self.app.app_context():
            self.assertIsNone(repo.get_market_snapshot(asset_id))

    def _edit(self, asset_id, doc, **extra):
        return self.client.post(
            f"/analysis/{asset_id}/edit",
            data={"csrf_token": self._token(f"/analysis/{asset_id}/edit"), "stock_name": doc["asset"]["name"],
                  "raw_markdown": "", "json_file": (io.BytesIO(json.dumps(doc).encode("utf-8")), "silver.json"),
                  "action": "publish", **extra},
            content_type="multipart/form-data",
        )

    def test_replaced_or_removed_feed_clears_old_snapshot(self):
        from portal.backend import analysis_repository as repo
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles()):
            asset_id = self._publish_silver()
        doc = silver_v21()
        doc["tracking"]["price_feed"]["symbol"] = "HDFCSILVER.NS"
        doc["tracking"]["price_feed"]["label"] = "NSE: HDFCSILVER (proxy)"
        with patch("portal.backend.analysis_market.fetch_stock_candles", side_effect=ValueError("no history")):
            self.assertEqual(self._edit(asset_id, doc).status_code, 302)
        with self.app.app_context():
            self.assertIsNone(repo.get_market_snapshot(asset_id))

        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles()):
            self.assertEqual(self._edit(asset_id, silver_v21()).status_code, 302)
        with self.app.app_context():
            self.assertEqual(repo.get_market_snapshot(asset_id)["symbol"], "SILVERBEES.NS")
        doc = silver_v21()
        doc["tracking"]["price_feed"] = None
        with patch("portal.backend.analysis_market.fetch_stock_candles", side_effect=AssertionError("no fetch expected")):
            self.assertEqual(self._edit(asset_id, doc).status_code, 302)
        with self.app.app_context():
            self.assertIsNone(repo.get_market_snapshot(asset_id))

    def test_feed_failure_keeps_report_prices_under_report_identity(self):
        with patch("portal.backend.analysis_market.fetch_stock_candles", side_effect=ValueError("no history")):
            asset_id = self._publish_silver()
        html = self.client.get(f"/analysis/{asset_id}").get_data(as_text=True)
        self.assertIn("Latest reported settlement</dt>", html)
        self.assertIn("· MCX SILVER 05MAY2027</small>", html)
        self.assertIn("Reported settlement observations, per 1 kg.", html)
        self.assertIn("The NSE: SILVERBEES (proxy) daily price feed has not loaded yet.", html)
        self.assertNotIn("ETF unit", html)
        self.assertNotIn("Daily price data for", html)
        data = _hero_data(self, html)
        self.assertEqual(data["market"]["unit"], "per 1 kg")
        self.assertEqual(data["subject"], "TEST SILVER FUTURES")

    def test_daily_update_reports_untracked_commodity_as_skipped(self):
        untracked = _make_commodity_v2()
        untracked["asset"]["name"] = "TEST SILVER MINI FUTURES"
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles()), \
                patch("stock_analysis.providers.public_data.discover_news", return_value=[]):
            self._publish_silver()
            untracked_id = self._publish_silver(untracked)
            response = self.client.post("/analysis/api/daily-update", headers={"Authorization": "Bearer parity-cron-secret"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(untracked_id, response.get_json()["market_skipped"])

    def test_stale_edit_shows_message_instead_of_error(self):
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles()):
            asset_id = self._publish_silver()
        response = self._edit(asset_id, silver_v21(), expected_updated_at="2000-01-01T00:00:00+00:00")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Stale edit", response.get_data(as_text=True))

    def test_delete_rejects_curated_ids(self):
        from portal.backend import analysis_repository as repo
        self._login_admin()
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles(80)):
            self.client.post("/analysis/admin/assets/cmd_mcx_gold/refresh-market",
                             data={"csrf_token": self._token("/analysis/cmd_mcx_gold")})
        self.client.post("/analysis/admin/review/market/cmd_mcx_gold/approve",
                         data={"csrf_token": self._token("/analysis/admin/review")})
        response = self.client.post("/analysis/cmd_mcx_gold/delete", data={"csrf_token": self._token("/analysis/cmd_mcx_gold")})
        self.assertEqual(response.status_code, 404)
        with self.app.app_context():
            self.assertIsNotNone(repo.get_market_snapshot("cmd_mcx_gold"))

    def test_curated_admin_shows_market_update_time(self):
        self._login_admin()
        self.assertIn("Market data not loaded yet", self.client.get("/analysis/cmd_mcx_gold").get_data(as_text=True))
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles(80)):
            self.client.post("/analysis/admin/assets/cmd_mcx_gold/refresh-market",
                             data={"csrf_token": self._token("/analysis/cmd_mcx_gold")})
        self.client.post("/analysis/admin/review/market/cmd_mcx_gold/approve",
                         data={"csrf_token": self._token("/analysis/admin/review")})
        self.assertIn("Market data updated", self.client.get("/analysis/cmd_mcx_gold").get_data(as_text=True))


# ---------------------------------------------------------------------------
# Phase 03 · Renderer parity for v2 stories (part 2)
# ---------------------------------------------------------------------------

def _full_equity_v21() -> dict:
    """Complete equity v2.1: 5 annual rows, 3 peers, 4 ownership quarters, a full
    business_vs_price row, flow, timeline (labelled), verdict (named scenarios),
    bullets and terms=['operating_margin']."""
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
    doc["datasets"]["annuals"]["rows"] = [
        {"year": "FY2022", "sales": 300, "operating_profit": 33, "net_profit": 21, "operating_cash_flow": 24},
        {"year": "FY2023", "sales": 330, "operating_profit": 36, "net_profit": 24, "operating_cash_flow": 26},
        {"year": "FY2024", "sales": 350, "operating_profit": 40, "net_profit": 26, "operating_cash_flow": 28},
        {"year": "FY2025", "sales": 400, "operating_profit": 48, "net_profit": 30, "operating_cash_flow": 32},
        {"year": "FY2026", "sales": 460, "operating_profit": 56, "net_profit": 36, "operating_cash_flow": 38},
    ]
    doc["datasets"]["peers"]["rows"] = [
        {"role": "subject", "name": "Test Polymers", "symbol": "TESTPOLY", "pe": 22.0, "pb": 3.5,
         "sales_growth_pct": 15.0, "op_margin_pct": 12.2},
        {"role": "peer", "name": "Peer A", "symbol": "PEERA", "pe": 25.0, "pb": 4.0,
         "sales_growth_pct": 12.0, "op_margin_pct": 11.0},
        {"role": "peer", "name": "Peer B", "symbol": "PEERB", "pe": 28.0, "pb": 3.0,
         "sales_growth_pct": 10.0, "op_margin_pct": 9.5},
    ]
    doc["datasets"]["ownership"]["rows"] = [
        {"quarter_end": "2025-09-30", "promoter_pct": 68.0, "fii_pct": 11.0, "dii_pct": 10.0, "retail_pct": 11.0},
        {"quarter_end": "2025-12-31", "promoter_pct": 69.0, "fii_pct": 10.8, "dii_pct": 10.1, "retail_pct": 10.1},
        {"quarter_end": "2026-03-31", "promoter_pct": 69.5, "fii_pct": 10.5, "dii_pct": 10.0, "retail_pct": 10.0},
        {"quarter_end": "2026-06-30", "promoter_pct": 70.0, "fii_pct": 10.2, "dii_pct": 9.8, "retail_pct": 10.0},
    ]
    doc["datasets"]["business_vs_price"]["rows"] = [
        {"horizon": "1Y", "financial_from": "FY2025", "financial_to": "FY2026",
         "price_from": "2025-12-08", "price_to": "2026-12-08",
         "sales_pct": 15.0, "profit_pct": 20.0, "price_pct": 18.0},
    ]
    by_id = {ch["id"]: ch for ch in doc["chapters"]}
    by_id["business"]["blocks"] = [
        {"type": "flow", "steps": [
            {"label": "Resin", "text": "Specialty polymers are made from petrochemical feedstock."},
            {"label": "Extrude", "text": "Pellets are extruded into film and sheet for customers."}]},
        {"type": "paragraph", "text": "The business turns commodity inputs into differentiated products."}]
    by_id["news"]["blocks"] = [{"type": "timeline", "events": [
        {"when": "Q4 2026", "date": "2026-12-01", "title": "New plant commissioning",
         "text": "Capacity expanded.", "label": "Plant", "affects": ["growth"], "refs": ["S1"]},
        {"when": "Q3 2026", "date": None, "title": "Management commentary", "text": "Guidance reiterated.", "refs": ["S1"]}]}]
    by_id["verdict"]["blocks"] = [{"type": "verdict",
                                   "optimism": ["Specialty mix"], "caution": ["Feedstock cost"],
                                   "scenarios": [
                                       {"case": "base", "text": "Steady growth", "name": "Steady"},
                                       {"case": "bull", "text": "Capacity pays off", "name": "Capacity"},
                                       {"case": "bear", "text": "Margins compress", "name": "Margin"}],
                                   "watch": ["Feedstock prices"]}]
    by_id["takeaways"]["blocks"] = [{"type": "bullets", "items": [
        "Specialty mix drives margin.", "Capacity expansion is the next lever.",
        "Watch feedstock costs.", "Balance sheet stays lean."]}]
    by_id["takeaways"]["terms"] = ["operating_margin"]
    return doc


def _full_silver_v21() -> dict:
    """Silver v2.1 extended with a chartable 4-row balances group (same period, group and unit)."""
    doc = silver_v21()
    doc["datasets"]["balances"]["rows"] = [
        {"period": "2026", "geography": "Global", "group": "end-use demand", "measure": "Industrial", "value": 680, "unit": "million troy oz"},
        {"period": "2026", "geography": "Global", "group": "end-use demand", "measure": "Jewelry", "value": 210, "unit": "million troy oz"},
        {"period": "2026", "geography": "Global", "group": "end-use demand", "measure": "Investment", "value": 350, "unit": "million troy oz"},
        {"period": "2026", "geography": "Global", "group": "end-use demand", "measure": "Other", "value": 90, "unit": "million troy oz"},
    ]
    return doc


def _hero_data(testcase, html: str) -> dict:
    m = re.search(r'<script type="application/json" id="story-data">(.*?)</script>', html, re.S)
    testcase.assertIsNotNone(m, "hero story-data JSON block missing")
    return json.loads(m.group(1))


class StoryParityRenderTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = create_app({
            "TESTING": True, "PRODUCTION": False, "BACKEND_MODE": "local",
            "DATABASE": str(Path(directory.name) / "test.sqlite"),
            "SECRET_KEY": "parity-test-only-secret", "CRON_SECRET": "parity-cron-secret",
            "ADMIN_PASSWORD": "sample-admin-test-password", "ADMIN_PASSWORD_HASH": "",
        })
        self.client = self.app.test_client()

    def _token(self, path="/login"):
        page = self.client.get(path, follow_redirects=True).get_data(as_text=True)
        m = re.search(r'name="csrf-token" content="([^"]+)"', page) or \
            re.search(r'name="csrf_token" value="([^"]+)"', page)
        return m.group(1)

    def _login_admin(self):
        self.client.post("/login", data={"csrf_token": self._token(), "login_type": "admin",
                                         "password": "sample-admin-test-password"})

    def _login_client(self):
        from portal.backend.database import get_db
        with self.app.app_context():
            get_db().execute("INSERT INTO clients(name,username,password_hash,password_changed) VALUES (?,?,?,1)",
                             ("Example client", "example", generate_password_hash("sample-client-password")))
            get_db().commit()
        self.client.post("/logout", data={"csrf_token": self._token("/analysis")})
        self.client.post("/login", data={"csrf_token": self._token(), "login_type": "client",
                                         "identifier": "@example", "client_password": "sample-client-password"})

    def _enable_client_access(self):
        from portal.backend.database import get_db
        with self.app.app_context():
            get_db().execute("INSERT INTO settings(key,value) VALUES ('analysis_client_access','on') "
                             "ON CONFLICT(key) DO UPDATE SET value='on'")
            get_db().commit()

    def _post(self, path, doc, action="publish"):
        self._login_admin()
        csrf = self._token(path)
        return self.client.post(
            path,
            data={"csrf_token": csrf, "stock_name": doc["asset"]["name"], "raw_markdown": "",
                  "json_file": (io.BytesIO(json.dumps(doc).encode("utf-8")), "doc.json"),
                  "action": action},
            content_type="multipart/form-data",
        )

    def _publish(self, path, doc):
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles(80)):
            response = self._post(path, doc)
        self.assertEqual(response.status_code, 302)
        return normalize_v2_story(parse_and_validate_v2(doc["asset"]["name"], json.dumps(doc)))["asset_id"]


    def test_equity_parity_components(self):
        asset_id = self._publish("/analysis/import", _full_equity_v21())
        html = self.client.get(f"/analysis/{asset_id}").get_data(as_text=True)
        for needle in ('class="story-flow"', 'data-chart="sales"', 'data-chart="margin"', 'data-chart="cash"',
                       'story-compare-table', 'data-chart="shareholding"', 'data-chart="divergence"',
                       'id="story-tech-chart"', 'id="story-rsi-chart"',
                       'class="story-sides"', 'class="story-takeaways"', 'story-lesson-card',
                       'id="story-outlook-chart"', "Current leaning"):
            self.assertIn(needle, html)
        self.assertNotIn('class="story-timeline"', html)
        self.assertNotIn('id="news"', html)
        self.assertIn('href="#source-1">S1</a>', html)
        self.assertIn('id="source-1"', html)
        # Imported divergence table drops the curated Delta/Reading columns.
        self.assertNotIn("Delta (Sales+Profit", html)
        self.assertIn("FY2025–FY2026 · 2025-12-08–2026-12-08", html)

    def test_commodity_parity_components(self):
        asset_id = self._publish("/analysis/import", _full_silver_v21())
        html = self.client.get(f"/analysis/{asset_id}").get_data(as_text=True)
        for needle in ('class="story-flow"', 'data-chart="demand"', 'class="story-drivers"',
                       'class="story-driver-reading"', 'data-lot-quantity="30"', "per 1 kg",
                       'id="story-tech-chart"', 'class="story-sides"',
                       'id="story-outlook-chart"', "NSE: SILVERBEES (proxy)"):
            self.assertIn(needle, html)
        self.assertNotIn('class="story-timeline"', html)
        self.assertNotIn('id="news"', html)
        # Gold-specific wording and the curated demand unit must not leak into Silver.
        self.assertNotIn("Gold proxy only", html)
        self.assertNotIn("tonnes", html)

    def test_no_duplication_between_component_and_evidence(self):
        asset_id = self._publish("/analysis/import", _full_silver_v21())
        html = self.client.get(f"/analysis/{asset_id}").get_data(as_text=True)
        # The flow step text is consumed by the component and must not reappear in evidence.
        self.assertEqual(html.count("Refined"), 1)
        # The verdict optimism line must not sit inside an "Evidence and details" panel.
        self.assertNotIn("Industrial use", html.split('class="story-chapter-evidence"', 1)[-1].split("</details>", 1)[0])


    def test_old_v2_without_tracking(self):
        # A commodity story saved before v2.1 has no tracking key, so no feed is ever configured.
        doc = _make_commodity_v2()
        asset_id = self._publish("/analysis/import", doc)
        admin_html = self.client.get(f"/analysis/{asset_id}").get_data(as_text=True)
        for needle in ('class="story-flow"', 'class="story-sides"',
                       'class="story-takeaways"', "A daily price chart appears once this story has a price feed.",
                       "Rendering checks"):
            self.assertIn(needle, admin_html)
        self.assertNotIn('class="story-timeline"', admin_html)

        self._login_client()
        self._enable_client_access()
        client = self.client.get(f"/analysis/{asset_id}")
        self.assertEqual(client.status_code, 200)
        client_html = client.get_data(as_text=True)
        self.assertNotIn("Rendering checks", client_html)
        self.assertIn('class="story-flow"', client_html)

    def test_one_null_annual_row(self):
        doc = _full_equity_v21()
        doc["datasets"]["annuals"]["rows"].append(
            {"year": "FY2027", "sales": 500, "operating_profit": None, "net_profit": 40, "operating_cash_flow": 42})
        asset_id = self._publish("/analysis/import", doc)
        html = self.client.get(f"/analysis/{asset_id}").get_data(as_text=True)
        # The remaining complete years still chart.
        for needle in ('data-chart="sales"', 'data-chart="margin"', 'data-chart="cash"'):
            self.assertIn(needle, html)
        self.assertIn("FY2027 omitted (incomplete)", html)

    def test_divergence_keys(self):
        from portal.backend.story_view_model import build_imported_story_view_model
        parsed = normalize_v2_story(parse_and_validate_v2(_full_equity_v21()["asset"]["name"],
                                                          json.dumps(_full_equity_v21())))
        vm = build_imported_story_view_model(parsed, parsed["asset_id"])
        ok_rows = [r for r in vm["divergence"]["rows"] if r.get("status") == "ok"]
        self.assertEqual(len(ok_rows), 1)
        row = ok_rows[0]
        self.assertEqual(row["sales_growth_pct"], 15.0)
        self.assertEqual(row["profit_growth_pct"], 20.0)
        self.assertEqual(row["price_change_pct"], 18.0)

    def test_curated_pages_unchanged(self):
        self._login_admin()
        token = self._token("/analysis/cmd_mcx_gold")
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles(80)):
            self.client.post("/analysis/admin/assets/cmd_mcx_gold/refresh-market", data={"csrf_token": token})
            self.client.post("/analysis/admin/review/market/cmd_mcx_gold/approve",
                             data={"csrf_token": self._token("/analysis/admin/review")})
            gold = self.client.get("/analysis/cmd_mcx_gold").get_data(as_text=True)
            bls = self.client.get("/analysis/eq_bls_polymers").get_data(as_text=True)
        self.assertIn("Change in contract value = move per 10 g × 100 × lots", gold)
        self.assertIn("Gold proxy only.", gold)
        self.assertIn("not MCX GOLD prices per 10 g or futures targets", gold)
        self.assertIn("When more cables and pipelines are built, BLS may have more opportunities", bls)

    def test_preview_round_trip(self):
        doc = _full_silver_v21()
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles(80)):
            preview = self._post("/analysis/import", doc, action="preview")
        self.assertEqual(preview.status_code, 200)
        html = preview.get_data(as_text=True)
        for needle in ("Preview: TEST SILVER FUTURES", 'class="story-flow"', 'name="raw_markdown" hidden'):
            self.assertIn(needle, html)

        # Publishing from the preview form saves the story.
        from html import unescape
        raw = unescape(re.search(r'name="raw_markdown" hidden>(.*?)</textarea>', html, re.S).group(1))
        csrf = self._token("/analysis/import")
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles(80)):
            pub = self.client.post("/analysis/import", data={
                "csrf_token": csrf, "stock_name": doc["asset"]["name"], "raw_markdown": raw, "action": "publish"},
                content_type="multipart/form-data")
        self.assertEqual(pub.status_code, 302)
        from portal.backend import analysis_repository as repo
        with self.app.app_context():
            saved = repo.get_imported_story(normalize_v2_story(parse_and_validate_v2(doc["asset"]["name"], raw))["asset_id"])
        self.assertIsNotNone(saved)

        # "Back to editing" returns the form with the JSON filled in.
        csrf = self._token("/analysis/import")
        edit = self.client.post("/analysis/import", data={
            "csrf_token": csrf, "stock_name": doc["asset"]["name"], "raw_markdown": raw, "action": "edit"},
            content_type="multipart/form-data")
        self.assertEqual(edit.status_code, 200)
        edit_html = edit.get_data(as_text=True)
        self.assertIn('name="raw_markdown"', edit_html)
        self.assertIn("TEST SILVER FUTURES", edit_html)

    def test_report_vs_feed_hero(self):
        asset_id = self._publish("/analysis/import", _full_silver_v21())
        html = self.client.get(f"/analysis/{asset_id}").get_data(as_text=True)
        data = _hero_data(self, html)
        closes = data["market"]["series"]["close"]
        # The hero chart uses the feed, not the report's settlement points.
        self.assertEqual(closes[0], 101.0)
        self.assertNotIn(92500, closes)
        for value in (90100, 91400):
            self.assertNotIn(value, closes)
        # The report points stay visible as an evidence table under the chart.
        self.assertIn("Observations cited in the research", html)
        self.assertIn("92500", html)

    def test_admin_delete_uses_csp_safe_confirmation(self):
        asset_id = self._publish("/analysis/import", _full_silver_v21())
        html = self.client.get(f"/analysis/{asset_id}").get_data(as_text=True)
        self.assertIn('data-confirm="Delete this story? This cannot be undone."', html)
        # The CSP sets script-src-attr 'none', so an inline handler would be skipped silently.
        self.assertNotRegex(html, r"<[^>]*\son[a-z]+\s*=")

    def test_single_report_point_renders(self):
        doc = _make_commodity_v2()
        doc["datasets"]["market"]["points"] = [{"date": "2026-12-08", "close": 92500}]
        self.assertEqual(self._post("/analysis/import", doc, action="preview").status_code, 200)
        asset_id = self._publish("/analysis/import", doc)
        page = self.client.get(f"/analysis/{asset_id}")
        self.assertEqual(page.status_code, 200)
        self.assertIn("1 observation since", page.text)
        self.assertNotIn("% overall", page.text)

    def test_missing_ownership_and_flat_sales(self):
        doc = _full_equity_v21()
        doc["datasets"]["ownership"]["rows"][-1].update(fii_pct=None, dii_pct=None)
        doc["datasets"]["annuals"]["rows"][-1]["sales"] = 300          # same as FY2022: 0% growth
        asset_id = self._publish("/analysis/import", doc)
        page = self.client.get(f"/analysis/{asset_id}")
        self.assertEqual(page.status_code, 200)
        self.assertNotIn("None%", page.text)
        self.assertIn("FII: —", page.text)
        self.assertIn("0% a year", page.text)

    def test_unsummarisable_annuals_get_their_own_reason(self):
        from portal.backend.story_view_model import build_imported_story_view_model
        doc = _full_equity_v21()
        doc["datasets"]["annuals"]["rows"][-1]["sales"] = 0
        parsed = normalize_v2_story(parse_and_validate_v2(doc["asset"]["name"], json.dumps(doc)))
        vm = build_imported_story_view_model(parsed, parsed["asset_id"])
        messages = " ".join(d["message"] for d in vm["diagnostics"])
        self.assertIsNone(vm["fundamentals"])
        self.assertIn("could not be summarised", messages)
        self.assertNotIn("At least 3 complete annual years", messages)

    def test_script_is_escaped(self):
        doc = _full_silver_v21()
        doc["chapters"][0]["blocks"][0]["steps"][0]["text"] = "<script>alert(1)</script>"
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles(80)):
            preview = self._post("/analysis/import", doc, action="preview")
        html = preview.get_data(as_text=True)
        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertIn("&lt;script&gt;", html)

    def test_key_number_flow_steps_and_no_duplicate_chart_sources(self):
        doc = _full_equity_v21()
        doc["chapters"][1]["key_number"] = {"value": "15% a year", "label": "Sales CAGR FY2022–FY2026"}
        doc["chapters"][0]["blocks"][0]["steps"].append({"label": "Collect", "text": "Receivables settle."})
        asset_id = self._publish("/analysis/import", doc)
        html = self.client.get(f"/analysis/{asset_id}").get_data(as_text=True)
        growth = re.search(r'id="growth".*?</section>', html, re.S).group(0)
        self.assertIn('class="story-key-number"', growth)
        self.assertIn("15% a year", growth)
        self.assertNotIn("story-chapter-evidence", growth)
        self.assertIn('data-steps="3"', html)
        self.assertNotIn("story-component-refs", growth)
        self.assertIsNone(re.search(r'id="news".*?</section>', html, re.S))
        self.assertIn('href="#source-1">S1</a>', html)

    def test_empty_hero_stats_omitted_when_no_market_or_fundamentals(self):
        doc = _make_equity_v2()
        doc["datasets"].pop("annuals", None)
        doc["asset"]["venue"] = None
        doc["asset"]["symbol"] = None
        asset_id = self._publish("/analysis/import", doc)
        html = self.client.get(f"/analysis/{asset_id}").get_data(as_text=True)
        self.assertNotIn('class="story-stats"', html)

    def test_hitl_discard_keeps_live_story_unchanged_and_clients_blocked(self):
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles(80)):
            asset_id = self._publish("/analysis/import", _full_silver_v21())
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles(120)):
            self.client.post(f"/analysis/admin/assets/{asset_id}/refresh-market",
                             data={"csrf_token": self._token(f"/analysis/{asset_id}")})
        from portal.backend import analysis_repository as repo
        with self.app.app_context():
            self.assertEqual(len(repo.get_market_snapshot(asset_id)["series"]["close"]), 80)
        self.client.post(f"/analysis/admin/review/market/{asset_id}/discard",
                         data={"csrf_token": self._token("/analysis/admin/review")})
        with self.app.app_context():
            self.assertEqual(len(repo.get_market_snapshot(asset_id)["series"]["close"]), 80)
            self.assertEqual(repo.count_pending_updates(), 0)
        self._login_client()
        self._enable_client_access()
        self.assertEqual(self.client.get("/analysis/admin/review").status_code, 403)

    def test_non_inr_currency_and_outlook_scenario_separation(self):
        usd_doc = _make_commodity_v2()
        usd_doc["asset"]["name"] = "TEST COMEX SILVER"
        usd_doc["asset"]["venue"] = "COMEX"
        usd_doc["asset"]["currency"] = "USD"
        usd_doc["asset"]["quote_unit"] = "per troy oz"
        usd_doc["datasets"]["contract_spec"]["currency"] = "USD"
        usd_doc["datasets"]["market"]["venue"] = "COMEX"
        usd_doc["datasets"]["market"]["currency"] = "USD"
        usd_doc["datasets"]["market"]["quote_unit"] = "per troy oz"
        usd_doc["datasets"]["market"]["points"] = [
            {"date": "2026-12-08", "close": 24.5},
            {"date": "2026-12-09", "close": 25.0},
        ]
        usd_id = self._publish("/analysis/import", usd_doc)
        usd_html = self.client.get(f"/analysis/{usd_id}").get_data(as_text=True)
        self.assertIn("$25.00", usd_html)
        self.assertNotIn("₹25.00", usd_html)
        self.assertIn('"currency": "USD"', usd_html)

        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles(80)):
            band_id = self._publish("/analysis/import", _full_silver_v21())
        band_html = self.client.get(f"/analysis/{band_id}").get_data(as_text=True)
        outlook_sec = band_html.split('id="outlook"')[1].split("What would change the view")[0]
        self.assertIn("Illustrative 21-session volatility ranges", outlook_sec)
        self.assertIn("Fundamental story scenarios (research horizon)", outlook_sec)
        vol_block = outlook_sec.split("Fundamental story scenarios (research horizon)")[0]
        fund_block = outlook_sec.split("Fundamental story scenarios (research horizon)")[1]
        self.assertIn("Current leaning", vol_block)
        self.assertNotIn("Current leaning", fund_block)
        self.assertNotIn("is-leaning", fund_block)

    def test_insufficient_evidence_without_key_number_or_scenarios_renders(self):
        doc = _make_commodity_v2()
        doc["asset"]["name"] = "TEST SPARSE ASSET"
        verdict = next(c for c in doc["chapters"] if c["id"] == "verdict")
        verdict.pop("key_number", None)
        verdict["answer"] = "Insufficient evidence: no verified exchange settlement for the stated expiry."
        verdict["blocks"][0]["scenarios"] = []
        asset_id = self._publish("/analysis/import", doc)
        html = self.client.get(f"/analysis/{asset_id}").get_data(as_text=True)
        verdict_sec = html.split('id="verdict"')[1].split('id="takeaways"')[0]
        self.assertIn("Insufficient evidence:", verdict_sec)
        self.assertNotIn("Three ways the next year could unfold", verdict_sec)
        self.assertNotIn('class="story-scenarios"', verdict_sec)


if __name__ == "__main__":
    unittest.main()
