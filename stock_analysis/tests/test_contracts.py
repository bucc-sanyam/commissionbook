"""Phase 1 unit tests for contracts and pilot fixtures."""
import unittest

from stock_analysis.contracts import ResearchRequest, ResearchRun
from stock_analysis.fixtures import PILOT_ASSETS, PILOT_FORECASTS, PILOT_SERIES


class TestContractsAndFixtures(unittest.TestCase):
    def test_pilot_assets_distinct_identities(self):
        bls = PILOT_ASSETS["eq_bls_polymers"]
        tech = PILOT_ASSETS["eq_technocraft_ventures"]
        gold = PILOT_ASSETS["cmd_mcx_gold"]

        bls.validate()
        tech.validate()
        gold.validate()

        self.assertNotEqual(bls.asset_id, tech.asset_id)
        self.assertNotEqual(bls.isin, tech.isin)
        self.assertNotEqual(bls.provider_mappings["nse"], tech.provider_mappings["nse"])
        self.assertEqual(gold.units, "₹ / 10 g")

    def test_mcx_gold_has_active_and_rolling_series(self):
        series_kinds = {s.series_kind for s in PILOT_SERIES["cmd_mcx_gold"]}
        self.assertIn("active_contract", series_kinds)
        self.assertIn("rolling_reference", series_kinds)

    def test_forecasts_have_five_horizons_and_valid_bounds(self):
        for asset_id, forecasts in PILOT_FORECASTS.items():
            self.assertEqual({f.horizon for f in forecasts}, {"1w", "1m", "3m", "6m", "1y"})
            for f in forecasts:
                f.validate()

    def test_client_request_separate_from_research_run(self):
        req = ResearchRequest(request_id="req_1", client_id="client_42", asset_text="Tata Elxsi")
        self.assertEqual(req.status, "requested")
        self.assertFalse(hasattr(req, "run_id"))
        run = ResearchRun(
            run_id="run_1",
            asset_id="eq_bls_polymers",
            kind="initial",
            cutoff="2026-12-08T00:00:00Z",
            idempotency_key="eq_bls_polymers:initial:2026-12-08",
        )
        self.assertEqual(run.state, "queued")


if __name__ == "__main__":
    unittest.main()
