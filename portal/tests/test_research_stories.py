"""Research stories: rendering, market snapshots, client access and the zero-provider-call rule."""
import re
import math
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from werkzeug.security import generate_password_hash

from portal.backend.web import create_app

DAY = 86400
def synthetic_candles(count=80):
    end = int(datetime(2026, 12, 7, 4, tzinfo=timezone.utc).timestamp())
    start = end - (count - 1) * DAY
    return {"status": "ok", "ticker": "EXAMPLE", "exchange": "NSE", "candles": [
        {"time": start + i * DAY, "open": 100 + i, "high": 102 + i, "low": 99 + i, "close": 101 + i, "volume": 1000 + i}
        for i in range(count)]}


class ResearchStoryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = create_app({
            "TESTING": True, "PRODUCTION": False, "BACKEND_MODE": "local",
            "DATABASE": str(Path(directory.name) / "test.sqlite"),
            "SECRET_KEY": "story-test-only-secret", "CRON_SECRET": "story-cron-secret",
            "ADMIN_PASSWORD": "sample-admin-test-password", "ADMIN_PASSWORD_HASH": "",
        })
        self.client = self.app.test_client()

    def _token(self, path="/login"):
        return re.search(r'name="csrf-token" content="([^"]+)"', self.client.get(path).text).group(1)

    def _login_admin(self):
        self.client.post("/login", data={"csrf_token": self._token(), "login_type": "admin",
                                         "password": "sample-admin-test-password"})

    def _login_client(self):
        from portal.backend.database import get_db
        with self.app.app_context():
            get_db().execute("INSERT INTO clients(name,username,password_hash,password_changed) VALUES (?,?,?,1)",
                             ("Example client", "example", generate_password_hash("sample-client-password")))
            get_db().commit()
        self.client.post("/login", data={"csrf_token": self._token(), "login_type": "client",
                                         "identifier": "@example", "client_password": "sample-client-password"})

    def _enable_client_access(self):
        from portal.backend.database import get_db
        with self.app.app_context():
            get_db().execute("INSERT INTO settings(key,value) VALUES ('analysis_client_access','on') "
                             "ON CONFLICT(key) DO UPDATE SET value='on'")
            get_db().commit()

    def test_story_pages_render_without_provider_calls(self):
        self._login_admin()
        with patch("portal.backend.analysis_market.fetch_stock_candles") as fetch, \
                patch("portal.backend.prices.fetch_stock_candles") as fetch_prices:
            for asset, expected in (("eq_bls_polymers", "What does BLS Polymers actually do?"),
                                    ("eq_technocraft_ventures", "What does Technocraft Ventures actually do?"),
                                    ("cmd_mcx_gold", "What are you actually buying with MCX GOLD?")):
                with self.subTest(asset=asset):
                    page = self.client.get("/analysis/" + asset)
                    self.assertEqual(page.status_code, 200)
                    self.assertIn(expected, page.text)
                    self.assertIn("Sources and method", page.text)
                    self.assertIn("Educational content, not investment advice", page.text)
                    self.assertIn("Price charts appear after the next daily market update.", page.text)
                    self.assertNotIn("Fixture report:", page.text)
                    self.assertNotIn('class="story-calc story-pe"', page.text)
                    self.assertNotIn('id="story-eps"', page.text)
                    self.assertIn('data-toc-link="outlook"', page.text)
                    self.assertNotIn("No scenario is assigned a probability", page.text)
                    self.assertLess(page.text.index('id="takeaways"'), page.text.index('id="outlook"'))
                    self.assertIn("At least 11 closing prices are needed", page.text)
                    if asset.startswith("eq_"):
                        self.assertIn("What is the market paying for it?", page.text)
            fetch.assert_not_called()
            fetch_prices.assert_not_called()

    def test_admin_refresh_stores_snapshot_and_page_reads_it(self):
        self._login_admin()
        token = self._token("/analysis/eq_bls_polymers")
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles()):
            response = self.client.post("/analysis/admin/assets/eq_bls_polymers/refresh-market", data={"csrf_token": token})
        self.assertEqual(response.status_code, 302)
        self.assertIn("/analysis/admin/review", response.headers["Location"])
        # Live story is unchanged before approval.
        pre_page = self.client.get("/analysis/eq_bls_polymers")
        self.assertNotIn('id="story-tech-chart"', pre_page.text)
        review = self.client.get("/analysis/admin/review")
        self.assertEqual(review.status_code, 200)
        self.assertIn("https://finance.yahoo.com/quote/BLSPOLY.NS/history/", review.text)
        self.assertIn('class="diff-line is-add"', review.text)
        self.client.post("/analysis/admin/review/market/eq_bls_polymers/approve",
                         data={"csrf_token": self._token("/analysis/admin/review")})
        with patch("portal.backend.analysis_market.fetch_stock_candles") as fetch:
            page = self.client.get("/analysis/eq_bls_polymers")
            fetch.assert_not_called()
        self.assertIn("The journey so far", page.text)
        self.assertIn('id="story-tech-chart"', page.text)
        self.assertIn("Behind the outlook", page.text)
        self.assertIn("Technical calculation and signal rules", page.text)
        self.assertIn('id="story-outlook-chart"', page.text)
        self.assertIn("Bull scenario", page.text)
        self.assertIn("Base scenario", page.text)
        self.assertIn("Bear scenario", page.text)

    def test_outlook_ranges_match_the_disclosed_method(self):
        from statistics import pstdev
        from portal.backend.analysis_market import build_illustrative_outlook
        closes = [100 * math.exp(0.01 * (i % 3)) for i in range(25)]
        snapshot = {"series": {"close": closes}, "last": {"date": "2026-12-08"}}
        result = build_illustrative_outlook(snapshot)
        returns = [math.log(b / a) for a, b in zip(closes[-21:], closes[-20:])]
        s = pstdev(returns) * math.sqrt(21)
        self.assertEqual(result["observations"], 20)
        self.assertEqual(result["horizon"], 21)
        for band, (lo, hi) in zip(result["bands"], [(1, 2), (-1, 1), (-2, -1)]):
            self.assertEqual(band["low"], round(closes[-1] * math.exp(lo * s), 2))
            self.assertEqual(band["high"], round(closes[-1] * math.exp(hi * s), 2))
            self.assertGreater(band["low"], 0)
            self.assertLess(band["low"], band["high"])
        bull, base, bear = result["bands"]
        self.assertEqual(bear["high"], base["low"])
        self.assertEqual(base["high"], bull["low"])

    def test_outlook_does_not_invent_ranges_without_usable_history(self):
        from portal.backend.analysis_market import build_illustrative_outlook
        for closes in ([], [100] * 10, [100] * 21, [100] * 20 + [0],
                       [100] * 20 + [float("nan")], [100] * 20 + [float("inf")]):
            result = build_illustrative_outlook({"series": {"close": closes}})
            self.assertFalse(result["available"])
            self.assertNotIn("bands", result)

    def test_outlook_leaning_requires_aligned_price_and_momentum(self):
        from portal.backend.analysis_market import build_illustrative_outlook
        rising = [100 + i for i in range(25)]
        falling = list(reversed(rising))
        for closes, rsi, expected in (
            (rising, 55, "bull"), (falling, 45, "bear"),
            (rising, 50, "base"), (falling, 60, "base"),
            (rising, None, None), (rising[-19:], 60, None),
            (rising, float("nan"), None),
        ):
            result = build_illustrative_outlook({
                "series": {"close": closes}, "last": {"date": "2026-12-08"}, "rsi14": rsi,
            })
            self.assertEqual(result["leaning"], expected)
            self.assertEqual(len(result["leaning_reasons"]), 2 if expected else 0)

    def test_gold_outlook_is_explicitly_a_proxy(self):
        self._login_admin()
        token = self._token("/analysis/cmd_mcx_gold")
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles()):
            self.client.post("/analysis/admin/assets/cmd_mcx_gold/refresh-market", data={"csrf_token": token})
        self.client.post("/analysis/admin/review/market/cmd_mcx_gold/approve",
                         data={"csrf_token": self._token("/analysis/admin/review")})
        page = self.client.get("/analysis/cmd_mcx_gold")
        self.assertEqual(page.status_code, 200)
        self.assertIn("not MCX GOLD prices per 10 g", page.text)

    def test_incomplete_session_is_dropped_during_market_hours(self):
        from portal.backend.analysis_market import _complete_sessions
        today_open = int(datetime(2026, 12, 8, 3, 45, tzinfo=timezone.utc).timestamp())
        rows = [{"time": today_open - DAY, "close": 101}, {"time": today_open, "close": 102},
                {"time": today_open + DAY, "close": 103}]
        during = datetime(2026, 12, 8, 6, 30, tzinfo=timezone.utc)   # 12:00 IST
        after = datetime(2026, 12, 8, 11, 0, tzinfo=timezone.utc)    # 16:30 IST
        self.assertEqual(len(_complete_sessions(rows, during)), 1)
        self.assertEqual(len(_complete_sessions(rows, after)), 2)

    def test_daily_update_refreshes_market_snapshots(self):
        with patch("portal.backend.analysis_market.fetch_stock_candles", return_value=synthetic_candles()), \
                patch("stock_analysis.providers.public_data.discover_news", return_value=[]):
            response = self.client.post("/analysis/api/daily-update", headers={"Authorization": "Bearer story-cron-secret"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(sorted(response.get_json()["market_refreshed"]),
                         ["cmd_mcx_gold", "eq_bls_polymers", "eq_technocraft_ventures"])

    def test_clients_need_the_switch_and_get_the_reader_shell(self):
        self._login_client()
        self.assertEqual(self.client.get("/analysis").status_code, 403)
        self._enable_client_access()
        library = self.client.get("/analysis")
        self.assertEqual(library.status_code, 200)
        self.assertIn("reader-topbar", library.text)
        self.assertNotIn('id="sidebar"', library.text)
        story = self.client.get("/analysis/eq_bls_polymers")
        self.assertEqual(story.status_code, 200)
        for hidden_admin_ui in ("Add analysis", "Refresh market &amp; news", "Refresh market & news", "Edit story", "Delete story", "Refresh market data"):
            self.assertNotIn(hidden_admin_ui, library.text)
            self.assertNotIn(hidden_admin_ui, story.text)
        self.assertIn("Research stories", self.client.get("/portal").text)

    def test_client_glossary_defaults_to_saved_and_hides_admin_decision_note(self):
        self._login_client()
        self._enable_client_access()
        token = self._token("/analysis")
        # Save one term and create an approved request with an admin_decision
        self.client.post("/analysis/api/learning/progress", json={"term_id": "cash_flow", "saved": True}, headers={"X-CSRF-Token": token})
        glossary = self.client.get("/analysis/glossary")
        self.assertEqual(glossary.status_code, 200)
        self.assertIn("My saved (1)", glossary.text)
        self.assertIn('data-vocab-filter="saved" aria-pressed="true"', glossary.text)
        self.assertIn("data-reader-back", glossary.text)
        self.assertNotIn("Back to Analysis", glossary.text)

        self.client.post("/analysis/requests", data={"csrf_token": token, "asset_text": "RNITAI", "note": ""})
        from portal.backend import analysis_repository as repo
        with self.app.app_context():
            reqs = repo.list_research_requests()
            repo.decide_research_request(reqs[0]["request_id"], "approved", "Reviewed in portal")
        library = self.client.get("/analysis")
        self.assertEqual(library.status_code, 200)
        self.assertIn("RNITAI", library.text)
        self.assertNotIn("Reviewed in portal", library.text)

    def test_clients_cannot_refresh_market_data(self):
        self._login_client()
        self._enable_client_access()
        token = self._token("/analysis")
        response = self.client.post("/analysis/admin/assets/eq_bls_polymers/refresh-market", data={"csrf_token": token})
        self.assertEqual(response.status_code, 403)


if __name__ == "__main__":
    unittest.main()


class TestEquityStoryNewSections(unittest.TestCase):
    def setUp(self):
        from portal.backend.web import create_app
        self.app = create_app({"TESTING": True, "ADMIN_PASSWORD": "sample-admin-test-password", "ADMIN_PASSWORD_HASH": ""})
        self.client = self.app.test_client()
        import re
        r = self.client.get("/login")
        m = re.search(r'name="csrf_token" value="([^"]+)"', r.get_data(as_text=True))
        self.client.post("/login", data={"csrf_token": m.group(1), "login_type": "admin", "password": "sample-admin-test-password"})

    def test_equity_stories_render_new_sections_and_gold_omits_them(self):
        for asset_id in ("eq_bls_polymers", "eq_technocraft_ventures"):
            res = self.client.get(f"/analysis/{asset_id}")
            self.assertEqual(res.status_code, 200)
            html = res.get_data(as_text=True)
            self.assertIn("story-compare-table", html)
            self.assertIn("data-chart=\"shareholding\"", html)
            self.assertIn("data-chart=\"divergence\"", html)
            self.assertIn("N/A (short history)", html)

        gold = self.client.get("/analysis/cmd_mcx_gold")
        self.assertEqual(gold.status_code, 200)
        gold_html = gold.get_data(as_text=True)
        self.assertNotIn("data-chart=\"shareholding\"", gold_html)
        self.assertNotIn("data-chart=\"divergence\"", gold_html)
        self.assertIn("Central banks (net)", gold_html)
        self.assertNotIn('"Bar and coin (India)"', gold_html)

    def test_clickable_sources_and_no_admin_sample_model_in_verdict(self):
        res = self.client.get("/analysis/eq_technocraft_ventures")
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        self.assertIn('href="#source-1">1</a>', html)
        self.assertIn('id="source-1"', html)
        self.assertNotIn("Sample scenario model", html)
        self.assertNotIn("story-admin-model", html)
