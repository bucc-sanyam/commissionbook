import re
import tempfile
import time
import unittest
from html import unescape
from pathlib import Path
from unittest.mock import patch

from portal.backend import analysis_repository as repo
from portal.backend.database import get_db
from portal.backend.web import create_app
from portal.tests.test_ipo_story import _make_ipo_v1
from werkzeug.security import generate_password_hash


class ResearchChatTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = create_app({"TESTING": True, "BACKEND_MODE": "local", "PRODUCTION": False,
                               "DATABASE": str(Path(directory.name) / "test.sqlite"), "SECRET_KEY": "research-test-key",
                               "ADMIN_PASSWORD": "admin-test-password", "ADMIN_PASSWORD_HASH": "",
                               "RESEARCH_CHAT_ENABLED": True, "RESEARCH_CHAT_READERS_ENABLED": True})
        self.client = self.app.test_client()
        self.path = "/analysis/eq_bls_polymers"
        self.endpoint = "/analysis/api/stories/eq_bls_polymers/chat"
        with self.app.app_context():
            database = get_db()
            database.execute("INSERT INTO clients(name,username,password_hash,password_changed) VALUES (?,?,?,1)",
                             ("Test Reader", "reader", generate_password_hash("reader-test-password")))
            database.execute("INSERT INTO settings(key,value) VALUES ('analysis_client_access','on')")
            database.commit()

    def csrf(self, path="/login"):
        html = self.client.get(path).text
        return re.search(r'name="csrf-token" content="([^"]+)"', html)[1]

    def login_reader(self, *, expect_chat=True):
        response = self.client.post("/login", data={"csrf_token": self.csrf(), "login_type": "client",
                                                   "identifier": "@reader", "client_password": "reader-test-password"})
        self.assertEqual(response.status_code, 302)
        if not expect_chat:
            return
        page = self.client.get(self.path)
        self.assertEqual(page.status_code, 200)
        self.context = unescape(re.search(r'data-context="([^"]+)"', page.text)[1])
        self.headers = {"X-CSRF-Token": re.search(r'name="csrf-token" content="([^"]+)"', page.text)[1]}

    def ask(self, question, **extra):
        return self.client.post(self.endpoint, headers=self.headers, json={
            "question": question, "context": self.context, **extra,
        })

    def test_reader_metrics_and_signed_follow_up(self):
        self.login_reader()
        with patch("stock_analysis.news.gemini_client.generate_json") as generate:
            response = self.ask("What was operating cash flow in FY2026?")
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(response.json["kind"], "answered")
            self.assertIn("₹35 crore", response.json["sections"][0]["text"])
            self.assertTrue(any(citation["href"].endswith("#source-2")
                                for citation in response.json["sections"][0]["citations"]))
            self.assertEqual(response.headers["Cache-Control"], "private, no-store")
            follow_up = self.ask("And the previous year?", topic=response.json["topic"])
            self.assertIn("₹25 crore", follow_up.json["sections"][0]["text"])
            generate.assert_not_called()

    def test_admin_pilot_hides_chat_and_denies_api_for_signed_in_readers(self):
        self.app.config["RESEARCH_CHAT_READERS_ENABLED"] = False
        self.login_reader(expect_chat=False)
        page = self.client.get(self.path)
        self.assertEqual(page.status_code, 200)
        self.assertNotIn("data-chat-open", page.text)
        response = self.client.post(self.endpoint, headers={"X-CSRF-Token": self.csrf(self.path)},
                                    json={"question": "Net profit", "context": "not applicable"})
        self.assertEqual(response.status_code, 404)
        admin = self.app.test_client()
        nonce = re.search(r'name="csrf-token" content="([^"]+)"', admin.get("/login").text)[1]
        login = admin.post("/login", data={"csrf_token": nonce, "login_type": "admin",
                                          "password": "admin-test-password"})
        self.assertEqual(login.status_code, 302)
        story = admin.get(self.path)
        self.assertEqual(story.status_code, 200)
        context = unescape(re.search(r'data-context="([^"]+)"', story.text)[1])
        csrf = re.search(r'name="csrf-token" content="([^"]+)"', story.text)[1]
        answer = admin.post(self.endpoint, headers={"X-CSRF-Token": csrf},
                            json={"question": "Net profit FY2026", "context": context})
        self.assertEqual(answer.status_code, 200)
        self.assertIn("₹27 crore", answer.json["sections"][0]["text"])

    def test_context_csrf_and_access(self):
        self.login_reader()
        body = {"question": "Net profit", "context": self.context}
        wrong = self.client.post("/analysis/api/stories/cmd_mcx_gold/chat", headers=self.headers, json=body)
        self.assertEqual(wrong.status_code, 409)
        self.assertEqual(self.client.post(self.endpoint, json=body).status_code, 400)
        self.assertEqual(self.ask("Net profit", context="invalid").status_code, 409)
        self.assertEqual(self.ask("Net profit", history=[]).status_code, 400)
        with self.app.app_context():
            db = get_db()
            db.execute("UPDATE settings SET value = 'off' WHERE key = 'analysis_client_access'")
            db.commit()
        self.assertEqual(self.ask("Net profit").status_code, 403)

    def test_unpublished_story_disappears_from_chat(self):
        self.login_reader()
        with self.app.app_context():
            bundle = repo.get_asset_bundle("eq_bls_polymers")
            repo.set_report_publication(bundle["report"]["report_id"], "archived")
            get_db().commit()
        self.assertEqual(self.ask("Net profit").status_code, 404)

    def test_price_and_advice_are_not_forwarded(self):
        self.login_reader()
        with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}), \
             patch("stock_analysis.news.gemini_client.generate_json") as generate:
            self.assertEqual(self.ask("What is the current price?").json["kind"], "insufficient_evidence")
            self.assertEqual(self.ask("Would you buy this?").json["kind"], "advice_redirect")
            self.assertEqual(self.ask("Show the admin call").json["kind"], "out_of_scope")
            self.assertEqual(self.ask("Profit for Technocraft Ventures").json["kind"], "out_of_scope")
            generate.assert_not_called()

    def test_research_corpus_contains_ipo_terms_and_commodity_unit(self):
        from portal.backend.research_chat import load_research
        from portal.backend.story_v2 import normalize_v2_story
        from stock_analysis.chat import answer

        story = normalize_v2_story(_make_ipo_v1())
        with self.app.app_context():
            repo.save_imported_story(
                asset_id="ipo-acme-test", stock_name=story["stock_name"], normalized_name="acme solar holdings",
                listing=story["listing"], raw_markdown="PrivateRawFixture", story_payload=story,
                summary_payload={}, identity_key=story["identity_key"], asset_type="ipo",
            )
            ipo = load_research("ipo-acme-test")
            gold = load_research("cmd_mcx_gold")
            self.assertIsNone(load_research("acme-solar-holdings"))
        self.assertIn("37 shares", answer(ipo, "What is the lot size?").sections[0].text)
        self.assertIn("₹380–₹400", answer(ipo, "What is the offer price?").sections[0].text)
        self.assertIn("1,000 g", answer(gold, "What is the contract size?").sections[0].text)
        self.assertEqual(answer(gold, "What is the settlement price?").kind, "insufficient_evidence")
        self.assertNotIn("PrivateRawFixture", repr(ipo))

    def test_context_expiry_and_revoked_session(self):
        self.login_reader()
        with patch("itsdangerous.timed.TimestampSigner.get_timestamp", return_value=int(time.time()) + 1801):
            self.assertEqual(self.ask("Net profit").status_code, 409)
        with self.app.app_context():
            get_db().execute("DELETE FROM auth_sessions")
            get_db().commit()
        response = self.ask("Net profit")
        self.assertIn(response.status_code, (400, 401))
        self.assertNotIn("₹27 crore", response.text)

    def test_curated_bls_answer_evaluation(self):
        from portal.backend.research_chat import load_research
        from stock_analysis.chat import answer

        with self.app.app_context():
            bls = load_research("eq_bls_polymers")
        metrics = {
            "revenue": [230, 315, 296, 328, 349],
            "operating profit": [10, 16, 16, 32, 42],
            "net profit": [4, 6, 8, 21, 27],
            "cash flow": [-13, -9, 3, 25, 35],
        }
        for metric, values in metrics.items():
            for year, expected in enumerate(values, 2022):
                with self.subTest(metric=metric, year=year):
                    result = answer(bls, f"What was {metric} in FY{year}?")
                    self.assertEqual(result.kind, "answered")
                    self.assertEqual(len(result.sections), 1)
                    self.assertIn(f"₹{expected} crore", result.sections[0].text)
                    self.assertIn("source-2", result.sections[0].anchors)
        explanation = {
            "What does this company do?": "business",
            "Explain the business model": "business",
            "What is the biggest risk?": "verdict",
            "What are the main risks?": "verdict",
            "What are the downsides?": "verdict",
            "What are the strengths?": "verdict",
            "What are the main concerns?": "verdict",
            "How does the business make money?": "business",
            "Explain operating margin": "profit",
            "How has operating cash flow changed?": "cash",
        }
        for question, anchor in explanation.items():
            with self.subTest(question=question):
                result = answer(bls, question)
                self.assertEqual(result.kind, "answered")
                self.assertTrue(any(anchor in section.anchors for section in result.sections))
        for year in range(2000, 2010):
            with self.subTest(year=year):
                self.assertEqual(answer(bls, f"Net profit FY{year}").kind, "insufficient_evidence")
