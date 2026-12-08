"""Phase 5 unit tests for calculations, corporate actions, and MCX expiry/rollover."""
import unittest

from stock_analysis.calculations import (
    adjust_for_split,
    build_mcx_rolling_series,
    compute_pb,
    compute_pe,
    compute_rsi,
    select_mcx_contract,
)


class TestCalculations(unittest.TestCase):
    def test_pe_and_pb_edge_cases(self):
        self.assertEqual(compute_pe(240.0, None)["status"], "unavailable")
        self.assertEqual(compute_pe(240.0, -5.0)["status"], "not_meaningful")
        self.assertEqual(compute_pe(240.0, 12.0)["value"], 20.0)
        self.assertEqual(compute_pb(100.0, 0.0)["status"], "not_meaningful")

    def test_rsi_insufficient_history(self):
        res = compute_rsi([100.0, 101.0, 102.0], period=14)
        self.assertEqual(res["status"], "insufficient_history")

    def test_stock_split_adjustment(self):
        rows = [
            {"date": "2026-11-01", "close": 400.0},
            {"date": "2026-11-10", "close": 205.0},
        ]
        adj = adjust_for_split(rows, split_ratio=2.0, ex_date="2026-11-10")
        self.assertEqual(adj[0]["close"], 200.0)
        self.assertEqual(adj[1]["close"], 205.0)

    def test_mcx_contract_selection_and_missing_next(self):
        contracts = [
            {"id": "GOLD_DEC", "expiry": "2026-12-05", "open_interest": 5000},
            {"id": "GOLD_FEB", "expiry": "2027-02-05", "open_interest": 12000},
        ]
        selected = select_mcx_contract(contracts, "2026-12-08")
        self.assertEqual(selected["id"], "GOLD_FEB")
        roll = build_mcx_rolling_series(contracts, "2026-12-08")
        self.assertTrue(roll["missing_next_contract"])
        self.assertEqual(roll["roll_date"], "2027-01-31")


if __name__ == "__main__":
    unittest.main()
