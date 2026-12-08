"""Tests for Phase 6 (workflow/resume), Phase 7 (forecasting), and Phase 8 (daily updates)."""
import tempfile
import unittest
from pathlib import Path

from stock_analysis.daily_updates import run_bounded_daily_updates
from stock_analysis.fixtures import PILOT_FORECASTS
from stock_analysis.forecasting import evaluate_forecast_outcome, historical_return_baseline, resolve_target_date
from stock_analysis.graph import run_initial_research
from stock_analysis.persistence import AnalysisStore


class TestWorkflowAndUpdates(unittest.TestCase):
    def test_interrupted_run_resumes_from_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = AnalysisStore(Path(tmpdir) / "runs.json")
            with self.assertRaises(RuntimeError):
                run_initial_research("eq_bls_polymers", "2026-12-08", store=store, fail_at_stage="forecast_calculation")
            resumed = run_initial_research("eq_bls_polymers", "2026-12-08", store=store)
            self.assertEqual(resumed.state, "draft_ready")
            self.assertIn("asset_resolution", resumed.checkpoint)
            self.assertIn("forecast_calculation", resumed.checkpoint)

    def test_forecast_baseline_and_evaluation(self):
        target_1w = resolve_target_date("2026-12-08", "1w")
        self.assertEqual(target_1w, "2026-12-15")
        closes = [100.0 + i for i in range(15)]
        base = historical_return_baseline(closes, "1m")
        self.assertEqual(base["status"], "ok")
        fc = PILOT_FORECASTS["eq_bls_polymers"][0]
        ev = evaluate_forecast_outcome(fc, fc.central)
        self.assertEqual(ev["status"], "evaluated")
        self.assertTrue(ev["in_range"])

    def test_bounded_daily_updates_idempotent(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = AnalysisStore(Path(tmpdir) / "runs.json")
            res1 = run_bounded_daily_updates(store=store)
            self.assertEqual(res1["completed"], 3)
            self.assertEqual(res1["failed"], 0)
            res2 = run_bounded_daily_updates(store=store)
            self.assertEqual(res2["completed"], 3)


if __name__ == "__main__":
    unittest.main()
