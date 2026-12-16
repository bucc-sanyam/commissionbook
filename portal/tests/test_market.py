from datetime import datetime, timezone
import unittest
from unittest.mock import patch

from portal.backend import analysis_market as am
from portal.backend import prices
from portal.backend.push import push_endpoint
from portal.backend.validation import ValidationError


class MarketTests(unittest.TestCase):
    def setUp(self):
        prices._provider_candles.cache_clear()
        self.addCleanup(prices._provider_candles.cache_clear)

    @patch("portal.backend.prices._chart_result", return_value=None)
    def test_unavailable_feed_has_no_prices(self, provider):
        result = prices.fetch_stock_candles("EXAMPLE")
        self.assertTrue(provider.called)
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["candles"], [])

    def test_quote_and_candles_follow_observed_provider_data(self):
        fixture = {"meta": {"regularMarketPrice": 12, "previousClose": 10}, "timestamp": [30, 20],
                   "indicators": {"quote": [{"open": [11, 10], "high": [14, 12], "low": [10, 9],
                                             "close": [12, 11], "volume": [20, 10]}]}}
        with patch("portal.backend.prices._chart_result", return_value=fixture) as provider:
            quote = prices.fetch_stock_quote("SAMPLE")
            candles = prices.fetch_stock_candles("SAMPLE")
        self.assertEqual(quote["change_pct"], 20)
        self.assertEqual(candles["source"], "live")
        self.assertEqual([row["close"] for row in candles["candles"]], [11, 12])
        self.assertEqual(provider.call_count, 2)

    def test_backfills_missing_previous_session_from_intraday_and_previous_close(self):
        ts_14 = int(datetime(2026, 12, 14, 9, 15, tzinfo=am.IST).timestamp())
        ts_15 = int(datetime(2026, 12, 15, 9, 15, tzinfo=am.IST).timestamp())
        ts_15_close = int(datetime(2026, 12, 15, 15, 15, tzinfo=am.IST).timestamp())
        ts_16 = int(datetime(2026, 12, 16, 9, 15, tzinfo=am.IST).timestamp())
        ts_now = int(datetime(2026, 12, 16, 14, 22, tzinfo=am.IST).timestamp())

        base_days = [
            (ts_14 - (24 - i) * 86400, round(100.0 + i * 0.15, 2))
            for i in range(24)
        ] + [(ts_14, 103.17)]
        daily_payload = {
            "meta": {"symbol": "GOLDBEES.NS", "regularMarketPrice": 102.45, "regularMarketTime": ts_now},
            "timestamp": [ts for ts, _ in base_days] + [ts_15, ts_16],
            "indicators": {"quote": [{
                "open": [c for _, c in base_days] + [None, 103.13],
                "high": [round(c + 0.5, 2) for _, c in base_days] + [None, 103.29],
                "low": [round(c - 0.5, 2) for _, c in base_days] + [None, 102.44],
                "close": [c for _, c in base_days] + [None, 102.45],
                "volume": [1000 for _ in base_days] + [None, 1500],
            }]},
        }
        intraday_payload = {
            "meta": {"symbol": "GOLDBEES.NS", "regularMarketPrice": 102.45, "previousClose": 103.38, "regularMarketTime": ts_now},
            "timestamp": [ts_15, ts_15_close, ts_16],
            "indicators": {"quote": [{
                "open": [103.12, 103.35, 103.08],
                "high": [103.67, 103.45, 103.29],
                "low": [103.04, 103.30, 102.43],
                "close": [103.25, 103.40, 102.45],
                "volume": [1000, 2000, 1500],
            }]},
        }

        def fake_chart(ticker, range_str, interval):
            if interval == "15m":
                return intraday_payload
            return daily_payload

        with patch("portal.backend.prices._chart_result", side_effect=fake_chart):
            candles = prices.fetch_stock_candles("GOLDBEES.NS", range_str="1y", interval="1d")
            snap = am.build_feed_snapshot(am.market_config_for("cmd_mcx_gold"), now=datetime(2026, 12, 16, 14, 22, tzinfo=am.IST))
            snap_after = am.build_feed_snapshot(am.market_config_for("cmd_mcx_gold"), now=datetime(2026, 12, 16, 16, 0, tzinfo=am.IST))

        self.assertEqual([round(c["close"], 2) for c in candles["candles"][-4:]], [103.45, 103.17, 103.38, 102.45])
        self.assertEqual(snap["last"], {"date": "2026-12-15", "close": 103.38})
        self.assertEqual(snap_after["last"], {"date": "2026-12-16", "close": 102.45})

    def test_backfills_post_close_session_and_tracked_market(self):
        prices._tracked_stock_market.cache_clear()
        self.addCleanup(prices._tracked_stock_market.cache_clear)
        ts_15 = int(datetime(2026, 12, 15, 9, 15, tzinfo=am.IST).timestamp())
        ts_16_open = int(datetime(2026, 12, 16, 9, 15, tzinfo=am.IST).timestamp())
        ts_16_close = int(datetime(2026, 12, 16, 15, 25, tzinfo=am.IST).timestamp())
        ts_eod = int(datetime(2026, 12, 16, 15, 35, tzinfo=am.IST).timestamp())

        daily_payload = {
            "meta": {"symbol": "GOLDBEES.NS", "regularMarketPrice": 102.62, "regularMarketTime": ts_eod},
            "timestamp": [ts_15, ts_16_open],
            "indicators": {"quote": [{
                "open": [103.12, None],
                "high": [103.67, None],
                "low": [103.04, None],
                "close": [103.38, None],
                "volume": [2000, None],
            }]},
        }
        intraday_payload = {
            "meta": {"symbol": "GOLDBEES.NS", "regularMarketPrice": 102.62, "previousClose": 103.38, "regularMarketTime": ts_eod},
            "timestamp": [ts_15, ts_16_open, ts_16_close],
            "indicators": {"quote": [{
                "open": [103.12, 103.13, 102.50],
                "high": [103.67, 103.29, 102.65],
                "low": [103.04, 102.44, 102.45],
                "close": [103.40, 102.55, 102.60],
                "volume": [2000, 1000, 500],
            }]},
        }
        with patch("portal.backend.prices._chart_result", side_effect=lambda t, r, iv: intraday_payload if iv == "15m" else daily_payload):
            markets = prices.fetch_tracked_stock_markets(["GOLDBEES.NS"])
        self.assertEqual([c["close"] for c in markets["GOLDBEES.NS"]["candles"]], [103.38, 102.62])

    def test_notification_provider_validation(self):
        endpoint = "https://fcm.googleapis.com/test-subscription"
        self.assertEqual(push_endpoint(endpoint), endpoint)
        with self.assertRaises(ValidationError):
            push_endpoint("https://example.test/test-subscription")
