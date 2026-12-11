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

    def test_zero_profit_does_not_crash_and_zero_sales_raises(self):
        rows = [
            {"year": "FY2023", "sales": 100, "operating_profit": 10, "net_profit": -5, "operating_cash_flow": 2},
            {"year": "FY2024", "sales": 110, "operating_profit": 11, "net_profit": 5, "operating_cash_flow": 0},
            {"year": "FY2025", "sales": 120, "operating_profit": 12, "net_profit": 0, "operating_cash_flow": 4},
        ]
        story = build_fundamental_story(rows, subject="Turnaround Co")
        self.assertIsNone(story["cash_conversion_total"])
        self.assertIsNone(story["cash_conversion_latest"])
        rows[1]["sales"] = 0
        with self.assertRaises(ValueError):
            build_fundamental_story(rows, subject="Zero Sales Co")


if __name__ == "__main__":
    unittest.main()


class TestNewEquityStoryCalculations(unittest.TestCase):
    def test_peer_valuation_summary(self):
        from stock_analysis.calculations.fundamentals import build_peer_valuation_summary

        res = build_peer_valuation_summary(
            {"name": "BLS Polymers", "symbol": "BLSPOLY", "pe": 24.2, "pb": 3.8},
            [
                {"name": "Peer A", "symbol": "PA", "pe": 20.0, "pb": 3.0},
                {"name": "Peer B", "symbol": "PB", "pe": -5.0, "pb": None},
            ],
            sector="Polymers",
        )
        self.assertEqual(res["peer_median_pe"], 20.0)
        self.assertEqual(res["pe_vs_median_pct"], 21.0)
        self.assertEqual(res["pe_position"], "premium")

    def test_shareholding_story_signals(self):
        from stock_analysis.calculations.fundamentals import build_shareholding_story

        pos = build_shareholding_story([
            {"quarter": "Mar 2026", "promoters_pct": 70.0, "fii_pct": 2.0, "dii_pct": 5.0, "retail_pct": 23.0},
            {"quarter": "Jun 2026", "promoters_pct": 70.2, "fii_pct": 2.1, "dii_pct": 5.2, "retail_pct": 22.5},
        ], subject="BLS Polymers")
        self.assertEqual(pos["signal"], "positive")
        self.assertEqual(pos["signal_label"], "High promoter stake")

        pledged = build_shareholding_story([
            {"quarter": "Mar 2026", "promoters_pct": 70.0, "fii_pct": 2.0, "dii_pct": 5.0, "retail_pct": 23.0, "pledged_pct": 12.5},
            {"quarter": "Jun 2026", "promoters_pct": 70.2, "fii_pct": 2.1, "dii_pct": 5.2, "retail_pct": 22.5, "pledged_pct": 14.0},
        ], subject="Pledged Co")
        self.assertEqual(pledged["signal"], "caution")
        self.assertIn("pledged", pledged["signal_label"].lower())

        caut = build_shareholding_story([
            {"quarter": "Mar 2026", "promoters_pct": 65.0, "fii_pct": 2.0, "dii_pct": 5.0, "retail_pct": 28.0},
            {"quarter": "Jun 2026", "promoters_pct": 62.5, "fii_pct": 2.0, "dii_pct": 5.0, "retail_pct": 30.5},
        ], subject="Sample Co")
        self.assertEqual(caut["signal"], "caution")

        single = build_shareholding_story([
            {"quarter": "Sep 2026", "promoters_pct": 60.0, "fii_pct": 2.0, "dii_pct": 5.0, "retail_pct": 33.0},
        ], subject="Single Q")
        self.assertEqual(single["signal"], "insufficient_history")

    def test_fundamental_price_divergence(self):
        from stock_analysis.calculations.fundamentals import build_fundamental_price_divergence

        res = build_fundamental_price_divergence([
            {"horizon": "1Y", "sales_growth_pct": 10.0, "profit_growth_pct": 20.0, "price_change_pct": -20.0},
            {"horizon": "3Y", "sales_growth_pct": 5.0, "profit_growth_pct": 5.0, "price_change_pct": 40.0},
            {"horizon": "5Y", "sales_growth_pct": None, "profit_growth_pct": None, "price_change_pct": None},
        ], subject="BLS Polymers")
        r1, r3, r5 = res["rows"]
        self.assertEqual(r1["combined_fundamental_pct"], 30.0)
        self.assertEqual(r1["delta_pct"], 50.0)
        self.assertEqual(r1["reading"], "fundamentals_ahead")
        self.assertEqual(r3["reading"], "price_ahead")
        self.assertEqual(r5["status"], "unavailable")
