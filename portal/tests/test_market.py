import unittest
from unittest.mock import patch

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
        with patch("portal.backend.prices._chart_result", return_value=fixture):
            quote = prices.fetch_stock_quote("SAMPLE")
            candles = prices.fetch_stock_candles("SAMPLE")
        self.assertEqual(quote["change_pct"], 20)
        self.assertEqual(candles["source"], "live")
        self.assertEqual([row["close"] for row in candles["candles"]], [11, 12])

    def test_notification_provider_validation(self):
        endpoint = "https://fcm.googleapis.com/test-subscription"
        self.assertEqual(push_endpoint(endpoint), endpoint)
        with self.assertRaises(ValidationError):
            push_endpoint("https://example.test/test-subscription")
