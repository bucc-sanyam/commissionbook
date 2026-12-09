import unittest

from stock_analysis.calculations.fundamentals import build_fundamental_story, cagr, join_words
from stock_analysis.calculations.metrics import compute_rsi
from stock_analysis.calculations.technicals import build_technical_snapshot, max_drawdown, rsi_series, sma

DAY = 86400
START = 1_790_000_000  # any fixed weekday-aligned timestamp works for these tests


def candles(closes, volume=1000):
    return [{"time": START + i * DAY, "open": c, "high": c + 1, "low": c - 1, "close": c, "volume": volume}
            for i, c in enumerate(closes)]


class TechnicalsTests(unittest.TestCase):
    def test_sma_and_rsi_match_reference(self):
        closes = [100 + (i % 7) - (i % 3) + i * 0.4 for i in range(40)]
        self.assertEqual(sma([1, 2, 3, 4], 2), [None, 1.5, 2.5, 3.5])
        self.assertEqual(rsi_series(closes)[-1], compute_rsi(closes)["value"])
        self.assertIsNone(rsi_series(closes[:10])[-1])

    def test_drawdown(self):
        self.assertEqual(max_drawdown([100, 120, 90, 130])["pct"], -25.0)

    def test_uptrend_needs_fifty_sessions(self):
        snap = build_technical_snapshot(candles([100 + i for i in range(80)]), subject="Example")
        self.assertEqual(snap["status"], "ok")
        self.assertEqual(snap["trend"], "uptrend")
        self.assertIn("uptrend", next(s["text"] for s in snap["narrative"] if s["id"] == "trend"))

    def test_short_history_is_limited_and_explained(self):
        snap = build_technical_snapshot(candles([100 + i for i in range(24)]), subject="Young listing")
        self.assertEqual(snap["status"], "limited")
        self.assertIsNone(snap["sma50"])
        self.assertEqual(snap["trend"], "short_up")
        self.assertTrue(any("Only 24 sessions" in line for line in snap["limitations"]))

    def test_missing_volume_skips_activity_sentence(self):
        snap = build_technical_snapshot(candles([100 + i for i in range(30)], volume=0), subject="Example")
        self.assertIsNone(snap["volume_ratio_20d"])
        self.assertNotIn("volume", [s["id"] for s in snap["narrative"]])

    def test_unavailable_without_history(self):
        self.assertEqual(build_technical_snapshot([], subject="Nothing")["status"], "unavailable")


class FundamentalsTests(unittest.TestCase):
    ROWS = [
        {"year": "FY2022", "sales": 230, "operating_profit": 10, "net_profit": 4, "operating_cash_flow": -13},
        {"year": "FY2023", "sales": 315, "operating_profit": 16, "net_profit": 6, "operating_cash_flow": -9},
        {"year": "FY2024", "sales": 296, "operating_profit": 16, "net_profit": 8, "operating_cash_flow": 3},
        {"year": "FY2025", "sales": 328, "operating_profit": 32, "net_profit": 21, "operating_cash_flow": 25},
        {"year": "FY2026", "sales": 349, "operating_profit": 42, "net_profit": 27, "operating_cash_flow": 35},
    ]

    def test_bls_polymers_figures(self):
        story = build_fundamental_story(self.ROWS, subject="BLS Polymers")
        self.assertEqual(story["sales_cagr_pct"], 11.0)
        self.assertEqual(story["operating_margin_pct"], [4.3, 5.1, 5.4, 9.8, 12.0])
        self.assertEqual(story["cash_conversion_total"], 0.62)
        self.assertEqual(story["cash_conversion_latest"], 1.3)
        self.assertEqual(story["negative_cash_years"], ["FY2022", "FY2023"])
        self.assertIn("negative in FY2022 and FY2023", story["notes"][2]["text"])
        self.assertIn("Sales dipped in FY2024.", story["notes"][0]["text"])

    def test_helpers(self):
        self.assertAlmostEqual(cagr(100, 121, 2), 0.1)
        self.assertIsNone(cagr(0, 10, 2))
        self.assertEqual(join_words(["A", "B", "C"]), "A, B and C")


if __name__ == "__main__":
    unittest.main()
