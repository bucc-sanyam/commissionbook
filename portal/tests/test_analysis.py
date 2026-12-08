"""Tests for Phase 2 & 3: Analysis routes, permissions, isolation, and learning."""
import tempfile
import unittest
from pathlib import Path

from portal.backend.web import create_app


class TestAnalysisPortal(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.config = {
            "TESTING": True, "PRODUCTION": False, "BACKEND_MODE": "local",
            "DATABASE": str(Path(directory.name) / "test.sqlite"),
            "SECRET_KEY": "analysis-test-only-secret",
            "ADMIN_PASSWORD": "sample-admin-test-password", "ADMIN_PASSWORD_HASH": "",
        }
        self.app = create_app(self.config)
        self.client = self.app.test_client()

    def test_requests_persist_across_app_instances(self):
        from portal.backend import analysis_repository as repository
        from portal.backend.database import get_db

        with self.app.app_context():
            created = repository.create_research_request("1", "Example equity")
            get_db().commit()

        with create_app(self.config).app_context():
            self.assertEqual(repository.list_research_requests("1"), [created])
            self.assertEqual(repository.list_research_requests("2"), [])

    def test_unauthenticated_blocked(self):
        res = self.client.get("/analysis")
        self.assertEqual(res.status_code, 302)
        api_res = self.client.get("/analysis/api/glossary/pe")
        self.assertEqual(api_res.status_code, 401)

    def _login_admin(self):
        import re
        res = self.client.get("/login")
        m = re.search(r'name="csrf_token" value="([^"]+)"', res.get_data(as_text=True))
        token = m.group(1) if m else ""
        self.client.post("/login", data={
            "csrf_token": token,
            "login_type": "admin",
            "password": "sample-admin-test-password",
        })
        res2 = self.client.get("/analysis")
        m2 = re.search(r'name="csrf_token" value="([^"]+)"', res2.get_data(as_text=True))
        return m2.group(1) if m2 else token

    def test_client_reads_published_and_submits_isolated_request(self):
        token = self._login_admin()

        res = self.client.get("/analysis")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"BLS Polymers", res.data)
        self.assertIn(b"MCX GOLD", res.data)

        # Submit research request
        post_res = self.client.post(
            "/analysis/requests",
            data={"asset_text": "Tata Elxsi", "note": "Check valuation", "csrf_token": token},
        )
        self.assertEqual(post_res.status_code, 302)

    def test_client_forbidden_from_admin_actions(self):
        with self.client.session_transaction() as sess:
            sess["client_id"] = 101
            sess["csrf_token"] = "test-csrf"
        res = self.client.post(
            "/analysis/admin/reports/rep_bls_v1/publish",
            data={"publication_state": "draft", "csrf_token": "test-csrf"},
        )
        self.assertIn(res.status_code, (400, 403))

    def test_learning_check_and_calculator(self):
        token = self._login_admin()

        calc = self.client.post(
            "/analysis/api/learning/calculate",
            json={"kind": "mcx_gold_lot", "inputs": {"move_per_10g": 100, "lots": 1}},
            headers={"X-CSRFToken": token},
        )
        self.assertEqual(calc.status_code, 200)
        self.assertEqual(calc.get_json()["result"], 10000.0)

        chk = self.client.post(
            "/analysis/api/learning/check",
            json={"term_id": "pe", "selected_index": 1},
            headers={"X-CSRFToken": token},
        )
        self.assertEqual(chk.status_code, 200)
        self.assertTrue(chk.get_json()["result"]["correct"])
        self.assertEqual(chk.get_json()["result"]["next_review_days"], 1)


if __name__ == "__main__":
    unittest.main()
