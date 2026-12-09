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

    def test_analysis_pages_render_and_request_forms_include_csrf(self):
        from html.parser import HTMLParser

        class FormTokens(HTMLParser):
            def __init__(self):
                super().__init__()
                self.forms = []
                self.current = None

            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs)
                if tag == "form":
                    self.current = {"action": attrs.get("action", ""), "csrf": False}
                elif tag == "input" and self.current is not None and attrs.get("name") == "csrf_token":
                    self.current["csrf"] = bool(attrs.get("value"))

            def handle_endtag(self, tag):
                if tag == "form" and self.current is not None:
                    self.forms.append(self.current)
                    self.current = None

        token = self._login_admin()
        self.client.post("/analysis/requests", data={"asset_text": "Example", "csrf_token": token})
        page = self.client.get("/analysis")
        parser = FormTokens()
        parser.feed(page.get_data(as_text=True))
        request_forms = [form for form in parser.forms if "/analysis/" in form["action"]]
        self.assertGreaterEqual(len(request_forms), 2)
        self.assertTrue(all(form["csrf"] for form in request_forms))

        for path in ("/analysis/eq_bls_polymers", "/analysis/glossary"):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, path)

    def test_learning_progress_accepts_csrf_header(self):
        token = self._login_admin()
        result = self.client.post(
            "/analysis/api/learning/progress",
            json={"term_id": "pe", "saved": True},
            headers={"X-CSRF-Token": token},
        )
        self.assertEqual(result.status_code, 200)
        self.assertTrue(result.get_json()["progress"]["saved_at"])

    def test_research_profiles_separate_sources_from_fixture_forecasts(self):
        self._login_admin()
        for asset, expected in (
            ("eq_bls_polymers", "BLS Polymers"),
            ("eq_technocraft_ventures", "Technocraft Ventures"),
            ("cmd_mcx_gold", "World Gold Council"),
        ):
            with self.subTest(asset=asset):
                response = self.client.get("/analysis/" + asset)
                self.assertEqual(response.status_code, 200)
                self.assertIn(expected, response.text)
                self.assertIn("Sources and method", response.text)
                self.assertIn("Educational content, not investment advice", response.text)
                self.assertIn("Scenarios describe possibilities to watch, not predictions or price targets.", response.text)
                self.assertIn("Technical readings describe historical end-of-day data.", response.text)
                self.assertIn("it is not a validated forecast.", response.text)
                self.assertNotIn("What changed today?", response.text)
                self.assertNotIn("Fixture report:", response.text)

    def test_client_access_to_analysis_remains_restricted(self):
        import re
        from werkzeug.security import generate_password_hash
        from portal.backend.database import get_db

        with self.app.app_context():
            get_db().execute(
                "INSERT INTO clients(name,username,password_hash) VALUES (?,?,?)",
                ("Example client", "example", generate_password_hash("sample-client-password")),
            )
            get_db().commit()
        login = self.client.get("/login")
        token = re.search(r'name="csrf_token" value="([^"]+)"', login.text).group(1)
        self.client.post("/login", data={
            "csrf_token": token, "login_type": "client",
            "identifier": "@example", "client_password": "sample-client-password",
        })
        self.assertEqual(self.client.get("/analysis").status_code, 403)

    def test_fixture_reports_do_not_mix_in_ledger_quotes(self):
        from unittest.mock import patch
        from portal.backend import analysis_repository as repository

        with self.app.app_context(), patch.object(repository, "_get_live_ticker_quote") as quote:
            items = repository.list_assets(include_drafts=True)
            bundle = repository.get_asset_bundle("cmd_mcx_gold", include_drafts=True)
            quote.assert_not_called()
            self.assertTrue(all(item["latest_quote"]["delay_status"] == "fixture" for item in items))
            self.assertTrue(all(item["delay_status"] == "fixture" for item in bundle["quotes"]))


if __name__ == "__main__":
    unittest.main()
