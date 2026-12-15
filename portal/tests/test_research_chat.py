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

    def test_company_news_is_absent_from_chat_and_tracker_even_with_legacy_flag(self):
        from portal.backend.admin_signals import build_signal_contexts, _render_batch_prompt
        from portal.backend.research_chat import current_research, load_research
        from stock_analysis.chat import answer

        self.app.config["RESEARCH_CHAT_NEWS_ENABLED"] = True
        asset_id = "eq_bls_polymers"
        imported = {"stock_name": "Sample Firm", "story": {"chapters": [
            {"id": "news", "answer": "Hidden news chapter."},
            {"id": "business", "answer": "Sample makes cables.", "blocks": [
                {"type": "timeline", "events": [{"title": "Hidden timeline", "text": "Hidden event."}]},
            ]},
        ]}}
        with self.app.test_request_context(self.path), \
             patch.object(repo, "get_latest_daily_briefing", side_effect=AssertionError("Unexpected briefing lookup")):
            reader = current_research(asset_id, is_admin=False)
            admin = load_research(asset_id, include_admin=True, include_news=True)
            contexts = build_signal_contexts([asset_id])
            with patch.object(repo, "get_imported_story", return_value=imported):
                sample = load_research("sample-firm", include_news=True)
        for research in (reader, admin, sample):
            self.assertFalse(any(e.kind == "news" or e.anchor == "news" for e in research.evidence))
        self.assertIn("Sample makes cables.", repr(sample.evidence))
        self.assertNotIn("Hidden", repr(sample.evidence))
        self.assertIsNone(admin.admin.news)
        self.assertNotIn("news", admin.admin.source_anchors)
        self.assertIn("outlook", admin.admin.source_anchors)
        self.assertIn("₹27 crore", answer(reader, "Net profit FY2026").sections[0].text)
        self.assertNotIn("news_summary", contexts[0])
        self.assertNotIn("Latest briefing news", _render_batch_prompt(contexts, "2026-12-15"))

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
        sub_res = answer(ipo, "Can you make a table of how many people subscribed by category?")
        self.assertEqual(sub_res.kind, "answered")
        self.assertEqual(sub_res.sections[0].table.caption, "IPO subscription by category")
        self.assertEqual(sub_res.sections[0].table.headers, ("Category", "Subscribers", "Subscription", "Shares Offered", "Shares Bid"))
        self.assertEqual(sub_res.sections[0].table.rows[2], ("Retail (RII)", "148,500", "3.80x", "10,500,000", "39,900,000"))
        self.assertEqual(sub_res.sections[0].table.rows[3][:3], ("Total", "152,668", "7.48x"))
        self.assertIn("subscription", sub_res.sections[0].anchors)
        self.assertIn("1,000 g", answer(gold, "What is the contract size?").sections[0].text)
        self.assertEqual(answer(gold, "What is the settlement price?").kind, "insufficient_evidence")
        self.assertNotIn("PrivateRawFixture", repr(ipo))

    def test_ipo_subscription_table_endpoint_for_reader_and_admin(self):
        from portal.backend.story_v2 import normalize_v2_story

        story = normalize_v2_story(_make_ipo_v1())
        with self.app.app_context():
            repo.save_imported_story(
                asset_id="ipo-acme-chat", stock_name=story["stock_name"], normalized_name="acme solar chat",
                listing=story["listing"], raw_markdown="Raw", story_payload=story,
                summary_payload={}, identity_key=story["identity_key"], asset_type="ipo",
            )
            get_db().commit()

        self.login_reader()
        ipo_page = self.client.get("/analysis/ipo-acme-chat")
        self.assertEqual(ipo_page.status_code, 200)
        reader_ctx = unescape(re.search(r'data-context="([^"]+)"', ipo_page.text)[1])
        reader_csrf = re.search(r'name="csrf-token" content="([^"]+)"', ipo_page.text)[1]
        r_chat = self.client.post(
            "/analysis/api/stories/ipo-acme-chat/chat",
            headers={"X-CSRF-Token": reader_csrf},
            json={"question": "How many people have subscribed to this IPO?", "context": reader_ctx},
        )
        self.assertEqual(r_chat.status_code, 200, r_chat.text)
        self.assertEqual(r_chat.json["kind"], "answered")
        table = r_chat.json["sections"][0]["table"]
        self.assertEqual(table["caption"], "IPO subscription by category")
        self.assertEqual(table["rows"][3][1], "152,668")
        self.assertTrue(any(c["href"].endswith("#subscription") for c in r_chat.json["sections"][0]["citations"]))

        admin = self.app.test_client()
        nonce = re.search(r'name="csrf-token" content="([^"]+)"', admin.get("/login").text)[1]
        self.assertEqual(admin.post("/login", data={
            "csrf_token": nonce, "login_type": "admin", "password": "admin-test-password",
        }).status_code, 302)
        admin_page = admin.get("/analysis/ipo-acme-chat")
        admin_ctx = unescape(re.search(r'data-context="([^"]+)"', admin_page.text)[1])
        admin_csrf = re.search(r'name="csrf-token" content="([^"]+)"', admin_page.text)[1]
        a_chat = admin.post(
            "/analysis/api/stories/ipo-acme-chat/chat",
            headers={"X-CSRF-Token": admin_csrf},
            json={"question": "Make a table of subscribers by category", "context": admin_ctx},
        )
        self.assertEqual(a_chat.status_code, 200, a_chat.text)
        self.assertEqual(a_chat.json["kind"], "answered")
        self.assertEqual(a_chat.json["sections"][0]["table"]["rows"][0][:3], ["QIB", "48", "12.40x"])

        for q, expected_caption, expected_cell in (
            ("Show objects of issue as a table", "Objects of the Fresh Issue", "₹720"),
            ("When do lock-in shares unlock?", "Statutory Lock-in & Unlock Calendar", "30 days"),
            ("Show ownership transition and WACA", "Ownership Transition & WACA", "₹18.5"),
        ):
            resp = self.client.post(
                "/analysis/api/stories/ipo-acme-chat/chat",
                headers={"X-CSRF-Token": reader_csrf},
                json={"question": q, "context": reader_ctx},
            )
            self.assertEqual(resp.status_code, 200, q)
            self.assertEqual(resp.json["kind"], "answered", q)
            self.assertEqual(resp.json["sections"][0]["table"]["caption"], expected_caption, q)
            self.assertIn(expected_cell, str(resp.json["sections"][0]["table"]["rows"]), q)

    def test_ipo_risk_timeline_events_are_extracted_for_chat(self):
        from portal.backend.research_chat import load_research
        from portal.backend.story_v2 import normalize_v2_story
        from stock_analysis.chat import answer

        doc = _make_ipo_v1("TIMELINE RISK IPO")
        doc["chapters"][7]["blocks"].append({
            "type": "timeline",
            "events": [
                {
                    "when": "FY2025",
                    "date": None,
                    "title": "SEBI tax litigation notice",
                    "text": "Pending ₹42 crore indirect tax dispute at appellate tribunal.",
                    "label": "Tax Risk",
                    "affects": ["risks_rhp"],
                    "refs": ["S1"],
                }
            ],
        })
        story = normalize_v2_story(doc)
        with self.app.app_context():
            repo.save_imported_story(
                asset_id="ipo-risk-timeline", stock_name=story["stock_name"], normalized_name="timeline risk ipo",
                listing=story["listing"], raw_markdown="Raw", story_payload=story,
                summary_payload={}, identity_key=story["identity_key"], asset_type="ipo",
            )
            research = load_research("ipo-risk-timeline")
        res = answer(research, "What does the SEBI tax litigation notice flag?")
        self.assertEqual(res.kind, "answered")
        self.assertIn("₹42 crore indirect tax dispute", res.sections[0].text)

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

    def test_published_starters_always_answered_across_stories(self):
        from portal.backend.research_chat import chat_ui, load_research
        from portal.backend.story_v2 import normalize_v2_story
        from stock_analysis.chat import answer

        story = normalize_v2_story(_make_ipo_v1())
        with self.app.app_context():
            repo.save_imported_story(
                asset_id="ipo-acme-starters", stock_name=story["stock_name"], normalized_name="acme solar starters",
                listing=story["listing"], raw_markdown="Raw", story_payload=story,
                summary_payload={}, identity_key=story["identity_key"], asset_type="ipo",
            )
            for asset_id in ("eq_bls_polymers", "eq_technocraft_ventures", "cmd_mcx_gold", "ipo-acme-starters"):
                with self.subTest(asset_id=asset_id):
                    research = load_research(asset_id)
                    self.assertIsNotNone(research)
                    # "What factors does the research track?" must always answer when watch/drivers exist
                    track = answer(research, "What factors does the research track?")
                    self.assertEqual(track.kind, "answered", f"{asset_id}: {track}")
                    # Every published starter in the UI must be directly answerable
                    with self.app.test_request_context(f"/analysis/{asset_id}"):
                        from flask import session
                        session["admin"] = False
                        ui = chat_ui(asset_id)
                        self.assertIsNotNone(ui)
                        self.assertFalse(ui["is_admin"])
                        self.assertNotIn("Can this be bought right now?", ui["starters"])
                        for starter in ui["starters"]:
                            res = answer(research, starter)
                            self.assertEqual(res.kind, "answered", f"{asset_id} starter {starter!r}: {res}")
                        session["admin"] = True
                        admin_ui = chat_ui(asset_id)
                        self.assertTrue(admin_ui["is_admin"])
                        self.assertIn("Can this be bought right now?", admin_ui["starters"])

    def test_can_this_be_bought_right_now_admin_only_and_hidden_from_clients(self):
        from stock_analysis.calculations.technicals import build_technical_snapshot

        candles = [
            {"time": 1_794_600_000 + i * 86400, "open": 225.0 + i, "high": 227.0 + i,
             "low": 224.0 + i, "close": 226.0 + i, "volume": 10000}
            for i in range(25)
        ]
        snapshot = build_technical_snapshot(candles, subject="BLS Polymers", unit="₹ / share")
        snapshot.update({"symbol": "BLSPOLY.NS", "label": "NSE: BLSPOLY", "currency": "INR",
                         "source": "Yahoo Finance chart data (end of day)", "source_kind": "feed"})
        with self.app.app_context():
            repo.save_admin_signals_batch([{
                "signal_id": "sig_test_buy",
                "asset_id": "eq_bls_polymers",
                "asset_name": "BLS Polymers",
                "asset_type": "equity",
                "symbol": "BLSPOLY.NS",
                "currency": "INR",
                "price_unit": "₹ / share",
                "price_basis": "NSE: BLSPOLY close",
                "is_proxy": False,
                "action": "BUY",
                "horizon": "Medium-term (3–12M)",
                "entry_price": 240.0,
                "target_price": 295.0,
                "stop_loss": 215.0,
                "confidence": "High",
                "rationale": "Margin expansion from 4.3% to 12.0% with positive operating cash flow.",
                "invalidation": "Close below ₹215 on rising borrowings.",
                "created_at": "2026-12-11T10:30:00+00:00",
                "model": "gemini-3.5-flash-lite",
                "outcome": None,
            }], generated_at="2026-12-11T10:30:00+00:00", model="gemini-3.5-flash-lite")
            repo.save_market_snapshot("eq_bls_polymers", snapshot)
            get_db().commit()

        # 1. Signed-in client (even when reader chat flag is on) never gets the admin call, targets, or buy answer
        self.login_reader()
        for blocked_q in (
            "can this be bought right now?",
            "if everything goes positive, what are the targets for next 1 week, 1 month and 1 year?",
        ):
            client_reply = self.ask(blocked_q)
            self.assertEqual(client_reply.status_code, 200)
            self.assertEqual(client_reply.json["kind"], "advice_redirect")
            client_text = " ".join(s["text"] for s in client_reply.json["sections"])
            self.assertNotIn("295.00", client_text)
            self.assertNotIn("250.00", client_text)
            self.assertNotIn("Call Tracker", " ".join(c["label"] for s in client_reply.json["sections"] for c in s["citations"]))

        # 2. Admin gets the requested desk call or calculated scenarios
        admin = self.app.test_client()
        nonce = re.search(r'name="csrf-token" content="([^"]+)"', admin.get("/login").text)[1]
        self.assertEqual(admin.post("/login", data={
            "csrf_token": nonce, "login_type": "admin", "password": "admin-test-password",
        }).status_code, 302)
        story = admin.get(self.path)
        self.assertEqual(story.status_code, 200)
        self.assertIn("Can this be bought right now?", story.text)
        admin_ctx = unescape(re.search(r'data-context="([^"]+)"', story.text)[1])
        admin_csrf = re.search(r'name="csrf-token" content="([^"]+)"', story.text)[1]
        # Client cannot replay admin context token
        self.assertEqual(self.ask("can this be bought right now?", context=admin_ctx).status_code, 409)
        admin_reply = admin.post(self.endpoint, headers={"X-CSRF-Token": admin_csrf}, json={
            "question": "can this be bought right now?",
            "context": admin_ctx,
        })
        self.assertEqual(admin_reply.status_code, 200, admin_reply.text)
        self.assertEqual(admin_reply.json["kind"], "answered")
        full = str(admin_reply.json["sections"])
        self.assertIn("BUY", full)
        self.assertIn("₹240.00", full)
        self.assertIn("₹295.00", full)
        self.assertNotIn("₹250.00", full)
        self.assertNotIn("RSI(14)", full)
        # Multi-horizon positive targets for admin
        horizon_reply = admin.post(self.endpoint, headers={"X-CSRF-Token": admin_csrf}, json={
            "question": "if everything goes positive, what are the targets for next 1 week, 1 month and 1 year?",
            "context": admin_ctx,
        })
        self.assertEqual(horizon_reply.status_code, 200, horizon_reply.text)
        self.assertEqual(horizon_reply.json["kind"], "answered")
        horizon_full = " ".join(s["text"] for s in horizon_reply.json["sections"])
        self.assertIn("1 week", horizon_full)
        self.assertIn("1 month", horizon_full)
        self.assertIn("1 year", horizon_full)
        self.assertNotIn("₹295.00", str(horizon_reply.json["sections"]))
        self.assertEqual(len(horizon_reply.json["sections"][0]["table"]["rows"]), 3)
        # Admin also gets published starter answers without "isn't covered"
        track_reply = admin.post(self.endpoint, headers={"X-CSRF-Token": admin_csrf}, json={
            "question": "What factors does the research track?",
            "context": admin_ctx,
        })
        self.assertEqual(track_reply.status_code, 200)
        self.assertEqual(track_reply.json["kind"], "answered")
        self.assertNotIn("isn’t covered", " ".join(s["text"] for s in track_reply.json["sections"]))

        # 3. Admin also gets an answer on assets without a stored admin call yet
        gold_story = admin.get("/analysis/cmd_mcx_gold")
        gold_ctx = unescape(re.search(r'data-context="([^"]+)"', gold_story.text)[1])
        gold_csrf = re.search(r'name="csrf-token" content="([^"]+)"', gold_story.text)[1]
        gold_reply = admin.post("/analysis/api/stories/cmd_mcx_gold/chat",
                                headers={"X-CSRF-Token": gold_csrf},
                                json={"question": "can this be bought right now?", "context": gold_ctx})
        self.assertEqual(gold_reply.status_code, 200)
        self.assertEqual(gold_reply.json["kind"], "answered")
        self.assertIn("No stored admin Gemini call", gold_reply.json["sections"][0]["text"])
