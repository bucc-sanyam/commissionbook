"""Tests for the admin-only Gemini buy/sell Call Tracker and accuracy audit."""
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from werkzeug.security import generate_password_hash

from portal.backend.web import create_app
from test_research_stories import synthetic_candles


def _mock_gemini_signals(**kwargs):
    prompt = kwargs.get("prompt", "")
    signals = []
    if "eq_bls_polymers" in prompt:
        signals.append({
            "asset_id": "eq_bls_polymers",
            "action": "BUY",
            "horizon": "Medium-term (6-12M)",
            "entry_price": 180.0,
            "target_price": 215.0,
            "stop_loss": 162.0,
            "confidence": "High",
            "price_unit": "₹ / share",
            "price_basis": "NSE: BLSPOLY close",
            "rationale": "Margins expanded to 12% alongside positive cash conversion.",
            "invalidation": "Margin drop back below 8% or working-capital bloat.",
        })
    if "cmd_mcx_gold" in prompt:
        signals.append({
            "asset_id": "cmd_mcx_gold",
            "action": "SELL",
            "horizon": "Short-term (1-3M)",
            "entry_price": 180.0,
            "target_price": 165.0,
            "stop_loss": 192.0,
            "confidence": "Medium",
            "price_unit": "₹ / ETF unit",
            "price_basis": "NSE: GOLDBEES (proxy) close",
            "rationale": "Jewellery softness leaves bullion vulnerable if real yields rise.",
            "invalidation": "Break above stop level on softer US real yields.",
        })
    if "eq_technocraft_ventures" in prompt:
        signals.append({
            "asset_id": "eq_technocraft_ventures",
            "action": "HOLD",
            "horizon": "Medium-term (6-12M)",
            "entry_price": 180.0,
            "target_price": None,
            "stop_loss": None,
            "confidence": "Medium",
            "price_unit": "₹ / share",
            "price_basis": "NSE: TECHNOCRAF close",
            "rationale": "Strong order book balanced by higher receivable days.",
            "invalidation": "Debtor days worsening above 140.",
        })
    return {"signals": signals}


class AdminSignalsTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = create_app({
            "TESTING": True,
            "PRODUCTION": False,
            "BACKEND_MODE": "local",
            "DATABASE": str(Path(directory.name) / "test.sqlite"),
            "SECRET_KEY": "signals-test-secret",
            "CRON_SECRET": "signals-cron-secret",
            "ADMIN_PASSWORD": "sample-admin-test-password",
            "ADMIN_PASSWORD_HASH": "",
        })
        self.client = self.app.test_client()
        market_fetch = patch("portal.backend.admin_signals.fetch_tracked_stock_markets", return_value={})
        self.fetch_tracked_stock_markets = market_fetch.start()
        self.addCleanup(market_fetch.stop)

    def _token(self, path="/login"):
        html = self.client.get(path, follow_redirects=True).get_data(as_text=True)
        m = re.search(r'name="csrf-token" content="([^"]+)"', html) or re.search(r'name="csrf_token" value="([^"]+)"', html)
        return m.group(1)

    def _login_admin(self):
        resp = self.client.post("/login", data={
            "csrf_token": self._token(),
            "login_type": "admin",
            "password": "sample-admin-test-password",
        })
        self.assertEqual(resp.status_code, 302)

    def _login_client(self):
        from portal.backend.database import get_db
        with self.app.app_context():
            db = get_db()
            db.execute(
                "INSERT INTO clients(name,username,password_hash,password_changed) VALUES (?,?,?,1)",
                ("Client One", "clientone", generate_password_hash("sample-client-password")),
            )
            db.execute("INSERT INTO settings(key,value) VALUES ('analysis_client_access','on') ON CONFLICT(key) DO UPDATE SET value='on'")
            db.commit()
        resp = self.client.post("/login", data={
            "csrf_token": self._token(),
            "login_type": "client",
            "identifier": "@clientone",
            "client_password": "sample-client-password",
        })
        self.assertEqual(resp.status_code, 302)

    def test_call_tracker_recovers_from_a_transient_gemini_error(self):
        from stock_analysis.news import GeminiError

        self._login_admin()
        token = self._token("/analysis")
        attempts = []

        def provider(**kwargs):
            attempts.append(kwargs)
            if len(attempts) == 1:
                raise GeminiError("server")
            return _mock_gemini_signals(**kwargs)

        with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}), \
             patch("portal.backend.admin_signals.generate_json", side_effect=provider), \
             patch("portal.backend.admin_signals.time.sleep"):
            response = self.client.post("/analysis/admin/signals/refresh",
                data={"asset_id": "eq_bls_polymers"},
                headers={"X-CSRF-Token": token, "Accept": "application/json"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["asset_ids"], ["eq_bls_polymers"])
        self.assertEqual(len(attempts), 2)
        self.assertEqual(response.json["remaining"], [])

    def test_tracker_separates_live_trade_from_saved_entry_and_completed_close(self):
        from datetime import datetime
        from portal.backend.admin_signals import evaluate_signal_row
        from portal.backend.analysis_market import IST, tracked_stock_observation

        def ts(day, hour, minute):
            return int(datetime(2026, 12, day, hour, minute, tzinfo=IST).timestamp())

        data = {"candles": [{"time": ts(11, 9, 15), "close": 75.45}, {"time": ts(14, 9, 15), "close": 81.72}],
                "quote": {"time": ts(14, 15, 5), "price": 81.25}}
        sig = {"asset_id": "sbc", "action": "SELL", "entry_price": 74.56, "stop_loss": 85, "symbol": "SBC.NS"}
        stored = {"sbc": {"symbol": "SBC.NS", "last": {"close": 74.56, "date": "2026-12-10"}}}
        during = tracked_stock_observation(data, datetime(2026, 12, 14, 15, 6, tzinfo=IST))
        row = evaluate_signal_row(sig, stored, {"SBC.NS": during})
        self.assertEqual(row["entry_price"], 74.56)
        self.assertEqual(row["current_display"], "₹81.25")
        self.assertEqual(row["current_label"], "Intraday price")
        self.assertEqual(row["current_timestamp"], "2026-12-14 · 15:05 IST")
        self.assertEqual(row["status_label"], "Against call (-)")
        self.assertEqual(evaluate_signal_row(sig, stored, {"SBC.BO": during})["current_label"], "Last stored close")
        after = tracked_stock_observation(data, datetime(2026, 12, 14, 15, 45, tzinfo=IST))
        self.assertEqual(after, {"price": 81.72, "date": "2026-12-14", "label": "Latest close"})

    def test_freshly_generated_call_uses_observed_price_and_timestamp(self):
        from portal.backend import analysis_repository as repo

        self._login_admin()
        quote = {"price": 190.25, "date": "2026-12-14", "time": "15:05 IST", "label": "Intraday price"}
        with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}), \
             patch("portal.backend.admin_signals._tracker_observations", return_value={"BLSPOLY.NS": quote}), \
             patch("portal.backend.admin_signals.generate_json", side_effect=_mock_gemini_signals) as provider:
            response = self.client.post("/analysis/admin/signals/refresh",
                    data={"asset_id": "eq_bls_polymers"},
                    headers={"X-CSRF-Token": self._token("/analysis"), "Accept": "application/json"})
            self.assertEqual(response.status_code, 200)
            self.assertIn("Intraday price: 190.25", provider.call_args.kwargs["prompt"])
            page = self.client.get("/analysis/admin/signals")
            self.assertIn("data-sig-field=\"current_label\">Intraday price", page.text)
            self.assertIn("2026-12-14 · 15:05 IST", page.text)
        with self.app.app_context():
            saved = repo.get_admin_signals()["latest"]["eq_bls_polymers"]
        self.assertEqual(saved["entry_price"], 190.25)
        self.assertIn("15:05 IST", saved["price_basis"])

    def test_client_is_blocked_and_never_sees_admin_calls(self):
        self._login_admin()
        with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}), \
             patch("portal.backend.admin_signals.generate_json", side_effect=_mock_gemini_signals):
            res = self.client.post(
                "/analysis/admin/signals/refresh",
                headers={"X-CSRF-Token": self._token("/analysis"), "Accept": "application/json"},
            )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["generated"], 3)

        self.client.post("/logout", data={"csrf_token": self._token("/analysis")})
        self._login_client()
        self.assertEqual(self.client.get("/analysis/admin/signals").status_code, 403)
        self.assertEqual(
            self.client.post("/analysis/admin/signals/refresh", headers={"X-CSRF-Token": self._token("/analysis")}).status_code,
            403,
        )
        self.assertEqual(
            self.client.post("/analysis/admin/signals/sig_fake/outcome", headers={"X-CSRF-Token": self._token("/analysis")}).status_code,
            403,
        )

        lib = self.client.get("/analysis").text
        story = self.client.get("/analysis/eq_bls_polymers").text
        for hidden in ("Admin Call Tracker", "admin-research-tabs", "admin-signal-banner", "Admin only"):
            self.assertNotIn(hidden, lib)
            self.assertNotIn(hidden, story)

    def test_refresh_market_triggers_gemini_signals_and_tracks_accuracy(self):
        from portal.backend import analysis_repository as repo
        from portal.backend.admin_signals import evaluate_signal_row
        from portal.backend.database import get_db

        self._login_admin()
        candles = synthetic_candles(80)
        with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}), \
             patch("portal.backend.analysis_market.fetch_stock_candles", return_value=candles), \
             patch("portal.backend.admin_signals.generate_json", side_effect=_mock_gemini_signals):
            resp = self.client.post(
                "/analysis/admin/assets/eq_bls_polymers/refresh-market",
                data={"csrf_token": self._token("/analysis/eq_bls_polymers")},
            )
            self.assertEqual(resp.status_code, 302)
            all_res = self.client.post(
                "/analysis/admin/signals/refresh",
                headers={"X-CSRF-Token": self._token("/analysis"), "Accept": "application/json"},
            )
            self.assertEqual(all_res.status_code, 200)

        # Approve staged BLS snapshot (HITL), then simulate price moves
        self.client.post(
            "/analysis/admin/review/market/eq_bls_polymers/approve",
            data={"csrf_token": self._token("/analysis/admin/review")},
        )
        with self.app.app_context():
            bls_snap = dict(repo.get_market_snapshot("eq_bls_polymers"))
            bls_snap["last"] = {"close": 216.0, "date": "2026-12-11"}
            repo.save_market_snapshot("eq_bls_polymers", bls_snap)
            gold_snap = dict(repo.get_market_snapshot("cmd_mcx_gold") or {"symbol": "GOLDBEES.NS", "sessions": 80, "first": {"date": "2026-09-01", "close": 150.0}, "series": {"time": [1], "close": [195.0]}, "returns": {}})
            gold_snap["last"] = {"close": 195.0, "date": "2026-12-11"}
            repo.save_market_snapshot("cmd_mcx_gold", gold_snap)
            get_db().commit()

        page = self.client.get("/analysis/admin/signals")
        self.assertEqual(page.status_code, 200)
        html = page.get_data(as_text=True)
        self.assertIn("Admin Call Tracker", html)
        self.assertIn("Target hit", html)
        self.assertIn("Stop hit", html)
        self.assertIn("+20.00%", html)
        self.assertIn("-8.33%", html)
        self.assertIn("50.0%", html)  # 1 win (BLS) out of 2 directional calls (BLS, Gold)
        self.assertNotRegex(html, r"<[^>]*\son[a-z]+\s*=")

        # Admin also sees the call strip on story page and tab on /analysis
        lib_html = self.client.get("/analysis").get_data(as_text=True)
        self.assertIn("/analysis/admin/signals", lib_html)
        story_html = self.client.get("/analysis/eq_bls_polymers").get_data(as_text=True)
        self.assertIn("admin-signal-banner", story_html)
        self.assertIn("BUY", story_html)

        # Manual outcome override works
        with self.app.app_context():
            sig_id = repo.get_admin_signals()["history"][0]["signal_id"]
        mark = self.client.post(
            f"/analysis/admin/signals/{sig_id}/outcome",
            data={"csrf_token": self._token("/analysis/admin/signals"), "outcome": "correct"},
            follow_redirects=True,
        )
        self.assertEqual(mark.status_code, 200)
        self.assertIn("Marked correct", mark.get_data(as_text=True))

        # Directional SELL gain check when price falls
        sell_eval = evaluate_signal_row(
            {"asset_id": "x", "action": "SELL", "entry_price": 100.0, "target_price": 85.0, "stop_loss": 110.0, "symbol": "X.NS"},
            {"x": {"symbol": "X.NS", "last": {"close": 90.0, "date": "2026-12-11"}}},
        )
        self.assertEqual(sell_eval["directional_return_pct"], 10.0)
        self.assertTrue(sell_eval["is_win"])

    def test_ipo_binary_conviction_and_clickable_run_timeline(self):
        from portal.backend import analysis_repository as repo
        from portal.backend.database import get_db
        from test_ipo_story import _make_ipo_v1

        self._login_admin()
        doc = _make_ipo_v1("OYO ORAREL IPO")
        doc["datasets"]["issue_terms"].update({
            "offer_stage": "draft",
            "pricing_method": None,
            "price_band_low": None,
            "price_band_high": None,
            "lot_size": None,
            "open_date": None,
            "close_date": None,
            "allotment_date": None,
            "listing_date": None,
        })
        pub = self.client.post("/analysis/import", data={
            "csrf_token": self._token("/analysis/import"),
            "stock_name": doc["asset"]["name"],
            "raw_markdown": json.dumps(doc),
            "action": "publish",
        }, follow_redirects=True)
        self.assertEqual(pub.status_code, 200)
        ipo_asset_id = pub.request.path.rsplit("/", 1)[-1]

        # Even if Gemini attempts HOLD for an IPO, _normalize_signal coerces it to binary BUY or SELL (DO NOT BUY)
        def _mock_ipo_hold_coercion(**kwargs):
            prompt = kwargs.get("prompt", "")
            self.assertIn("HOLD is forbidden", prompt)
            signals = _mock_gemini_signals(**kwargs)["signals"]
            if ipo_asset_id in prompt:
                signals.append({
                    "asset_id": ipo_asset_id,
                    "action": "HOLD",
                    "horizon": "IPO Subscription",
                    "entry_price": None,
                    "target_price": None,
                    "stop_loss": None,
                    "confidence": "High",
                    "price_unit": "₹ / share",
                    "price_basis": "Draft DRHP (price TBD)",
                    "rationale": "Avoid at this stage: rich implied valuation and cash burn risks remain unresolved.",
                    "invalidation": "Sharp profitability inflection before RHP pricing.",
                })
            return {"signals": signals}

        with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}), \
             patch("portal.backend.admin_signals.generate_json", side_effect=_mock_ipo_hold_coercion):
            res = self.client.post(
                "/analysis/admin/signals/refresh",
                data={"asset_id": ipo_asset_id, "csrf_token": self._token("/analysis/admin/signals")},
                follow_redirects=True,
            )
        self.assertEqual(res.status_code, 200)
        html_day1 = res.get_data(as_text=True)
        self.assertIn("DO NOT BUY", html_day1)
        self.assertIn("Conviction · Do Not Buy", html_day1)
        self.assertNotIn("Neutral / Watch", html_day1)

        # Story banner on the IPO page also displays DO NOT BUY instead of Neutral
        story_banner_html = self.client.get(f"/analysis/{ipo_asset_id}").get_data(as_text=True)
        self.assertIn("DO NOT BUY", story_banner_html)
        self.assertIn("Conviction · Do Not Buy", story_banner_html)

        # Simulate a second run on a later date switching DO NOT BUY -> BUY IPO
        with self.app.app_context():
            first_sig = dict(repo.get_admin_signals()["latest"][ipo_asset_id])
            repo.save_admin_signals_batch([{
                **first_sig,
                "signal_id": "sig_day2_buy",
                "action": "BUY",
                "confidence": "High",
                "rationale": "Updated RHP valuation reset makes risk-reward attractive for subscription.",
                "invalidation": "Margin slip below 12%.",
                "created_at": "2099-01-02T04:00:00+00:00",
            }], generated_at="2099-01-02T04:00:00+00:00", model="test-model")
            get_db().commit()

        page = self.client.get("/analysis/admin/signals")
        self.assertEqual(page.status_code, 200)
        page_html = page.get_data(as_text=True)
        self.assertIn("BUY IPO", page_html)
        self.assertIn('class="signal-run-svg"', page_html)
        self.assertIn('class="sig-track-line"', page_html)
        self.assertIn('data-run-idx="0"', page_html)
        self.assertIn('data-run-idx="1"', page_html)
        # Embedded JSON timeline holds both Day 1 DO NOT BUY and Day 2 BUY IPO for click switching
        runs_match = re.search(r'<script type="application/json" class="sig-runs-data">(.*?)</script>', page_html, re.DOTALL)
        self.assertIsNotNone(runs_match)
        runs = json.loads(runs_match.group(1))
        self.assertEqual([r["action_label"] for r in runs], ["DO NOT BUY", "BUY IPO"])
        self.assertEqual([r["cy"] for r in runs], [76, 16])
        self.assertFalse(runs[0]["is_latest"])
        self.assertTrue(runs[1]["is_latest"])
        self.assertNotRegex(page_html, r"<[^>]*\son[a-z]+\s*=")

    def test_missing_gemini_key_returns_503_gracefully(self):
        self._login_admin()
        with patch.dict("os.environ", {"GEMINI_API_KEY": ""}):
            res = self.client.post(
                "/analysis/admin/signals/refresh",
                headers={"X-CSRF-Token": self._token("/analysis"), "Accept": "application/json"},
            )
        self.assertEqual(res.status_code, 503)
        self.assertEqual(res.get_json()["error"], "gemini_not_configured")


if __name__ == "__main__":
    unittest.main()
