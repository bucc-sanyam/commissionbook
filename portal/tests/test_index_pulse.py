"""Phase 04: Nifty 50 and Bank Nifty cards on the library page."""
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from portal.backend.web import create_app

DAY = 86400
IST = timezone(timedelta(hours=5, minutes=30))
NOW_UTC = datetime(2026, 12, 9, 6, 12, tzinfo=timezone.utc)  # 11:42 IST


def index_candles(count=30):
    """Daily candles ending yesterday (IST), built from the fixed 'now' injected by the tests."""
    last_day = (NOW_UTC - timedelta(days=1)).date()                # Tuesday 8 Dec
    ts_last = int(datetime(last_day.year, last_day.month, last_day.day, tzinfo=IST).timestamp())
    return [{"time": ts_last - (count - 1 - i) * DAY, "open": 24000.0 + i, "high": 24010.0 + i,
             "low": 23990.0 + i, "close": 24005.0 + i, "volume": 100000} for i in range(count)]


def yahoo_result(candles, price=24100.0, ts=None):
    """A Yahoo-shaped chart result for ^NSEI with a live quote in meta."""
    return {
        "meta": {"symbol": "^NSEI", "regularMarketPrice": price, "regularMarketTime": ts if ts is not None else int(NOW_UTC.timestamp())},
        "timestamp": [c["time"] for c in candles],
        "indicators": {"quote": [{
            "open": [c["open"] for c in candles], "high": [c["high"] for c in candles],
            "low": [c["low"] for c in candles], "close": [c["close"] for c in candles],
            "volume": [c["volume"] for c in candles]}]},
    }


def index_chart_data(candles=None, quote=True, *, stamp=NOW_UTC):
    """What fetch_index_chart returns after _chart_result is patched."""
    data = {"status": "ok", "symbol": "^NSEI", "candles": candles if candles is not None else index_candles(),
            "quote": None, "source": "Yahoo Finance chart data"}
    if quote:
        data["quote"] = {"price": 24100.0, "time": int(stamp.timestamp())}
    return data


class FetchIndexChartTests(unittest.TestCase):
    def test_rejects_symbols_outside_the_allow_list(self):
        from portal.backend import prices
        with patch.object(prices, "_chart_result") as chart:
            for symbol in ("RELIANCE.NS", "^GSPC"):
                result = prices.fetch_index_chart(symbol)
                self.assertEqual(result["status"], "unavailable")
                self.assertEqual(result["candles"], [])
                self.assertIsNone(result["quote"])
        chart.assert_not_called()

    def test_rejects_unknown_ranges_and_intervals(self):
        from portal.backend import prices
        with patch.object(prices, "_chart_result") as chart:
            self.assertEqual(prices.fetch_index_chart("^NSEI", range_str="10y")["status"], "unavailable")
            self.assertEqual(prices.fetch_index_chart("^NSEI", interval="2d")["status"], "unavailable")
        chart.assert_not_called()

    def test_returns_candles_and_quote_from_yahoo_result(self):
        from portal.backend import prices
        candles = index_candles(30)
        with patch.object(prices, "_chart_result", return_value=yahoo_result(candles)):
            result = prices.fetch_index_chart("^NSEI")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(len(result["candles"]), 30)
        self.assertEqual(result["candles"][0]["close"], candles[0]["close"])
        self.assertIsNotNone(result["quote"])
        self.assertEqual(result["quote"]["price"], 24100.0)

    def test_unavailable_when_yahoo_has_no_candles(self):
        from portal.backend import prices
        with patch.object(prices, "_chart_result", return_value=None):
            result = prices.fetch_index_chart("^NSEI")
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["candles"], [])

    def test_index_chart_backfills_missing_daily_session_from_intraday(self):
        from portal.backend import prices
        candles = index_candles(29)[:-1]  # 28 bars ending 2026-12-07
        ts_08_open = int(datetime(2026, 12, 8, 9, 15, tzinfo=IST).timestamp())
        ts_08_close = int(datetime(2026, 12, 8, 15, 15, tzinfo=IST).timestamp())
        ts_09_open = int(datetime(2026, 12, 9, 9, 15, tzinfo=IST).timestamp())
        daily = yahoo_result(candles)
        daily["timestamp"].extend([ts_08_open, ts_09_open])
        bars = daily["indicators"]["quote"][0]
        bars["open"].extend([None, 24080.0])
        bars["high"].extend([None, 24120.0])
        bars["low"].extend([None, 24050.0])
        bars["close"].extend([None, 24100.0])
        bars["volume"].extend([None, 1000])

        intraday = {
            "meta": {"symbol": "^NSEI", "regularMarketPrice": 24100.0, "previousClose": 24055.25,
                     "regularMarketTime": int(NOW_UTC.timestamp())},
            "timestamp": [ts_08_open, ts_08_close, ts_09_open],
            "indicators": {"quote": [{
                "open": [24010.0, 24040.0, 24080.0],
                "high": [24065.0, 24060.0, 24120.0],
                "low": [24005.0, 24035.0, 24050.0],
                "close": [24045.0, 24058.0, 24100.0],
                "volume": [500, 600, 1000],
            }]},
        }
        with patch.object(prices, "_chart_result", side_effect=lambda sym, rng, iv: intraday if iv == "15m" else daily):
            result = prices.fetch_index_chart("^NSEI")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(len(result["candles"]), 30)
        self.assertEqual(result["candles"][-2]["close"], 24055.25)


class IntradayQuoteTests(unittest.TestCase):
    """_intraday_quote: same-day, 09:15–15:30 IST, never in the future."""

    def _quote(self, ist_dt):
        return {"price": 24100.0, "time": int(ist_dt.timestamp())}

    def test_none_outside_market_hours_and_for_other_days(self):
        from portal.backend.analysis_market import _intraday_quote
        last = index_candles(30)[-1]
        now = datetime(2026, 12, 9, 11, 42, tzinfo=IST)
        self.assertIsNone(_intraday_quote(self._quote(datetime(2026, 12, 9, 8, 59, tzinfo=IST)), last, now))
        self.assertIsNone(_intraday_quote(self._quote(datetime(2026, 12, 9, 15, 31, tzinfo=IST)), last, now))
        self.assertIsNone(_intraday_quote(self._quote(datetime(2026, 12, 8, 17, 12, tzinfo=IST)), last, now))

    def test_none_for_future_timestamps(self):
        from portal.backend.analysis_market import _intraday_quote
        last = index_candles(30)[-1]
        now = datetime(2026, 12, 9, 11, 42, tzinfo=IST)
        self.assertIsNone(_intraday_quote(self._quote(datetime(2026, 12, 9, 12, 0, tzinfo=IST)), last, now))

    def test_set_during_the_session(self):
        from portal.backend.analysis_market import _intraday_quote
        last = index_candles(30)[-1]
        quote = _intraday_quote(self._quote(datetime(2026, 12, 9, 11, 42, tzinfo=IST)), last, NOW_UTC)
        self.assertIsNotNone(quote)
        self.assertEqual(quote["price"], 24100.0)
        self.assertEqual(quote["time_ist"], "11:42")
        self.assertEqual(quote["date"], "2026-12-09")
        expected = round((24100.0 / last["close"] - 1) * 100, 2)
        self.assertEqual(quote["change_pct_vs_close"], expected)

    def test_none_when_today_already_has_a_complete_close(self):
        from portal.backend.analysis_market import _intraday_quote
        now = datetime(2026, 12, 9, 22, 0, tzinfo=IST)            # after 15:45 IST: today's bar is complete
        last_today = dict(index_candles(30)[-1], time=int(datetime(2026, 12, 9, 4, 15, tzinfo=timezone.utc).timestamp()))
        self.assertIsNone(_intraday_quote(self._quote(datetime(2026, 12, 9, 14, 0, tzinfo=IST)), last_today, now))


class BuildIndexSnapshotTests(unittest.TestCase):
    def test_last_expected_session_respects_holiday_and_cutoff(self):
        from portal.backend.analysis_market import expected_completed_session
        with patch.dict("os.environ", {"RESEARCH_EXCHANGE_HOLIDAYS": "2026-12-09",
                                       "RESEARCH_SPECIAL_SESSIONS": "2026-12-12"}):
            cases = [
                (datetime(2026, 12, 9, 17, tzinfo=IST), "2026-12-08"),
                (datetime(2026, 12, 10, 15, 44, tzinfo=IST), "2026-12-08"),
                (datetime(2026, 12, 10, 15, 45, tzinfo=IST), "2026-12-10"),
                (datetime(2026, 12, 13, 18, tzinfo=IST), "2026-12-12"),
            ]
            for seen, day in cases:
                self.assertEqual(expected_completed_session(seen).isoformat(), day)

    def test_partial_today_bar_is_not_used_as_the_close(self):
        from portal.backend.analysis_market import build_index_snapshot
        candles = index_candles(30)                                # ends Tuesday (yesterday)
        today_ts = int(datetime(2026, 12, 9, 4, 15, tzinfo=timezone.utc).timestamp())  # Wednesday's partial bar
        candles.append({"time": today_ts, "open": 24500.0, "high": 24550.0,
                        "low": 24480.0, "close": 24540.0, "volume": 5})
        now = datetime(2026, 12, 9, 11, 42, tzinfo=IST)            # before 15:45 IST
        snapshot = build_index_snapshot("idx_nifty50", index_chart_data(candles=candles, quote=False), now=now)
        self.assertEqual(snapshot["sessions"], 30)                 # the partial bar was dropped
        self.assertEqual(snapshot["last"]["close"], candles[-2]["close"])
        self.assertEqual(snapshot["last"]["date"], "2026-12-08")

    def test_partial_bar_is_kept_when_the_session_has_closed(self):
        from portal.backend.analysis_market import build_index_snapshot
        candles = index_candles(30)                                # ends Tuesday (yesterday)
        today_ts = int(datetime(2026, 12, 9, 4, 15, tzinfo=timezone.utc).timestamp())  # Wednesday's bar
        candles.append({"time": today_ts, "open": 24500.0, "high": 24550.0,
                        "low": 24480.0, "close": 24540.0, "volume": 100})
        now = datetime(2026, 12, 9, 17, 12, tzinfo=IST)            # after 15:45 IST on a session day
        snapshot = build_index_snapshot("idx_nifty50", index_chart_data(candles=candles, quote=False), now=now)
        self.assertEqual(snapshot["sessions"], 31)                 # the bar is complete, so it is kept
        self.assertEqual(snapshot["last"]["close"], 24540.0)

    def test_after_close_the_today_bar_is_kept(self):
        from portal.backend.analysis_market import build_index_snapshot
        candles = index_candles(30)
        today_ts = int(datetime(2026, 12, 9, 4, 15, tzinfo=timezone.utc).timestamp())  # Wednesday's complete bar
        candles.append({"time": today_ts, "open": 24500.0, "high": 24550.0,
                        "low": 24480.0, "close": 24540.0, "volume": 100})
        now = datetime(2026, 12, 9, 23, 0, tzinfo=IST)             # after 15:45 IST
        snapshot = build_index_snapshot("idx_nifty50", index_chart_data(candles=candles, quote=False), now=now)
        self.assertEqual(snapshot["sessions"], 31)
        self.assertEqual(snapshot["last"]["close"], 24540.0)

    def test_requires_at_least_two_sessions(self):
        from portal.backend.analysis_market import build_index_snapshot
        with self.assertRaises(ValueError):
            build_index_snapshot("idx_nifty50", index_chart_data(candles=index_candles(1), quote=False))

    def test_duplicate_bars_for_today(self):
        from portal.backend.analysis_market import build_index_snapshot
        candles = index_candles(30)
        for minutes, close in ((0, 24520.0), (300, 24540.0)):      # Yahoo can return two bars for one day
            ts = int(datetime(2026, 12, 9, 4, 15, tzinfo=timezone.utc).timestamp()) + minutes * 60
            candles.append({"time": ts, "open": 24500.0, "high": 24550.0, "low": 24480.0, "close": close, "volume": 5})
        during = build_index_snapshot("idx_nifty50", index_chart_data(candles=candles, quote=False),
                                      now=datetime(2026, 12, 9, 14, 0, tzinfo=IST))
        self.assertEqual(during["sessions"], 30)                    # neither partial bar becomes a close
        self.assertEqual(during["last"]["date"], "2026-12-08")
        after = build_index_snapshot("idx_nifty50", index_chart_data(candles=candles, quote=False),
                                     now=datetime(2026, 12, 9, 17, 0, tzinfo=IST))
        self.assertEqual(after["sessions"], 31)                     # one bar per day, the latest one
        self.assertEqual(after["last"]["close"], 24540.0)


class IndexPulseRouteTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = create_app({
            "TESTING": True, "PRODUCTION": False, "BACKEND_MODE": "local",
            "DATABASE": str(Path(directory.name) / "test.sqlite"),
            "SECRET_KEY": "pulse-test-only-secret", "CRON_SECRET": "pulse-cron-secret",
            "ADMIN_PASSWORD": "sample-admin-test-password", "ADMIN_PASSWORD_HASH": "",
        })
        self.client = self.app.test_client()

    def _token(self, path="/login"):
        import re
        page = self.client.get(path, follow_redirects=True).get_data(as_text=True)
        m = re.search(r'name="csrf-token" content="([^"]+)"', page) or \
            re.search(r'name="csrf_token" value="([^"]+)"', page)
        return m.group(1)

    def _login_admin(self):
        response = self.client.post("/login", data={"csrf_token": self._token(), "login_type": "admin",
                                                    "password": "sample-admin-test-password",
                                                    "confirm": "sample-admin-test-password"})
        self.assertEqual(response.status_code, 302)

    def test_part_indices_refreshes_both_with_bearer(self):
        import portal.backend.analysis_market as am
        with patch.object(am, "fetch_index_chart", return_value=index_chart_data()):
            response = self.client.post(
                "/analysis/api/daily-update?part=indices",
                headers={"Authorization": "Bearer pulse-cron-secret"})
        body = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(body["part"], "indices")
        self.assertEqual(sorted(body["indices_refreshed"]), ["idx_banknifty", "idx_nifty50"])
        self.assertEqual(body["failed"], [])

    def test_part_indices_requires_credentials(self):
        import portal.backend.analysis_market as am
        with patch.object(am, "fetch_index_chart", return_value=index_chart_data()) as fetch:
            response = self.client.post("/analysis/api/daily-update?part=indices")
        # require_csrf() runs before the route's credential check, so an unauthenticated POST is rejected at 400.
        self.assertIn(response.status_code, (400, 401))
        fetch.assert_not_called()

    def test_without_part_the_response_has_no_index_keys_and_no_index_calls(self):
        import portal.backend.analysis_market as am
        with patch.object(am, "fetch_index_chart") as fetch, \
                patch.object(am, "fetch_stock_candles", return_value={"status": "unavailable", "candles": []}), \
                patch("stock_analysis.providers.public_data.discover_news", return_value=[]):
            response = self.client.post(
                "/analysis/api/daily-update", headers={"Authorization": "Bearer pulse-cron-secret"})
        body = response.get_json()
        self.assertEqual(response.status_code, 200)
        for key in ("part", "indices_refreshed", "indices_failed"):
            self.assertNotIn(key, body)
        fetch.assert_not_called()

    def test_library_page_shows_both_cards_after_refresh(self):
        import portal.backend.analysis_market as am
        with patch.object(am, "fetch_index_chart", return_value=index_chart_data()):
            self.client.post("/analysis/api/daily-update?part=indices",
                             headers={"Authorization": "Bearer pulse-cron-secret"})
        self._login_admin()
        html = self.client.get("/analysis").get_data(as_text=True)
        for needle in ("Nifty 50", "Bank Nifty", "24,034.00", "+0.00%", "Close · 8 Dec 2026"):
            self.assertIn(needle, html)
        self.assertNotIn("Awaiting update", html)
        # The quote is only shown while the snapshot is under 30 minutes old and in-session:
        # with real time it is stale, so no intraday line appears.
        self.assertNotIn("may be delayed", html)

    def test_library_page_shows_fresh_intraday_quote(self):
        import portal.backend.analysis_market as am
        refresh = am.refresh_index_snapshots
        with patch.object(am, "fetch_index_chart", return_value=index_chart_data()), \
                patch.object(am, "refresh_index_snapshots", side_effect=lambda: refresh(now=NOW_UTC)):
            self.client.post("/analysis/api/daily-update?part=indices",
                             headers={"Authorization": "Bearer pulse-cron-secret"})
        self._login_admin()
        load = am.load_index_pulse
        with patch.object(am, "load_index_pulse", side_effect=lambda: load(now=NOW_UTC)):
            html = self.client.get("/analysis").get_data(as_text=True)
        for needle in ("Intraday 24,100.00 at 11:42 IST", "may be delayed"):
            self.assertIn(needle, html)

    def test_intraday_quote_is_hidden_once_the_session_ends(self):
        import portal.backend.analysis_market as am
        refreshed = datetime(2026, 12, 9, 15, 20, tzinfo=IST)
        refresh, load = am.refresh_index_snapshots, am.load_index_pulse
        with patch.object(am, "fetch_index_chart", return_value=index_chart_data(stamp=refreshed)), \
                patch.object(am, "refresh_index_snapshots", side_effect=lambda: refresh(now=refreshed)):
            self.client.post("/analysis/api/daily-update?part=indices",
                             headers={"Authorization": "Bearer pulse-cron-secret"})
        self._login_admin()
        with patch.object(am, "load_index_pulse", side_effect=lambda: load(now=refreshed + timedelta(minutes=5))):
            self.assertIn("may be delayed", self.client.get("/analysis").get_data(as_text=True))
        with patch.object(am, "load_index_pulse", side_effect=lambda: load(now=refreshed - timedelta(hours=2))):
            self.assertNotIn("may be delayed", self.client.get("/analysis").get_data(as_text=True))
        with patch.object(am, "load_index_pulse", side_effect=lambda: load(now=refreshed + timedelta(minutes=20))):
            self.assertNotIn("may be delayed", self.client.get("/analysis").get_data(as_text=True))

    def test_odd_provider_payload_marks_index_failed(self):
        import portal.backend.analysis_market as am
        with patch.object(am, "fetch_index_chart", side_effect=AttributeError("'list' object has no attribute 'get'")):
            response = self.client.post("/analysis/api/daily-update?part=indices",
                                        headers={"Authorization": "Bearer pulse-cron-secret"})
        self.assertEqual(response.status_code, 503)
        self.assertEqual(sorted(response.get_json()["indices_failed"]), ["idx_banknifty", "idx_nifty50"])

    def test_library_page_without_snapshots_awaits_update(self):
        self._login_admin()
        html = self.client.get("/analysis").get_data(as_text=True)
        self.assertEqual(html.count("Awaiting update"), 2)
        self.assertNotIn("may be delayed", html)


if __name__ == "__main__":
    unittest.main()
