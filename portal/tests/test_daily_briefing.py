"""Daily briefing integration and access checks, without network access."""
import re
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from portal.backend.web import create_app
from stock_analysis.news import NewsItem


def assessment(ident):
    return {"id": ident, "impact": "positive", "confidence": "medium", "horizon": "days",
            "summary": "RBI policy update. https://evil.example", "why": "Financing can change.",
            "item_ids": ["N1", "N999"], "watch_next": None}


def generate(**kwargs):
    if "indices" in kwargs["schema"]["properties"]:
        return {"summary": "RBI policy update.", "key_items": [{"item_id": "N1", "why": "Policy"}],
                "indices": [assessment("idx_nifty50"), assessment("idx_banknifty")]}
    return {"assets": [assessment("eq_bls_polymers"), assessment("eq_technocraft_ventures"), assessment("cmd_mcx_gold")]}


class DailyBriefingTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = create_app({"TESTING": True, "PRODUCTION": False, "BACKEND_MODE": "local",
            "DATABASE": str(Path(directory.name) / "test.sqlite"), "SECRET_KEY": "briefing-test-secret",
            "CRON_SECRET": "briefing-cron-secret", "ADMIN_PASSWORD": "sample-admin-test-password", "ADMIN_PASSWORD_HASH": ""})
        self.client = self.app.test_client()
        self.item = NewsItem("N1", "https://example.org/rbi", "RBI policy update",
                             "BLS Polymers, Technocraft Ventures and MCX Gold", "rbi", "RBI", "official",
                             datetime.now(timezone.utc).isoformat(), "abc")
        self.bearer = {"Authorization": "Bearer briefing-cron-secret"}

    def token(self, path="/login"):
        return re.search(r'name="csrf-token" content="([^"]+)"', self.client.get(path).text).group(1)

    def login(self):
        response = self.client.post("/login", data={"csrf_token": self.token(), "login_type": "admin", "password": "sample-admin-test-password"})
        self.assertEqual(response.status_code, 302)

    def run_briefing(self, suffix="?slot=manual"):
        with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}), \
             patch("portal.backend.daily_briefing.collect_news", return_value=([self.item], {"rbi": "ok:1"})), \
             patch("portal.backend.daily_briefing.discover_gdelt", return_value=[]), \
             patch("stock_analysis.news.briefing.generate_json", side_effect=generate):
            return self.client.post("/analysis/api/daily-briefing" + suffix, headers=self.bearer)

    def test_disabled_and_auth(self):
        self.assertEqual(self.client.post("/analysis/api/daily-briefing").status_code, 400)
        token = self.token()
        self.assertEqual(self.client.post("/analysis/api/daily-briefing", headers={"X-CSRF-Token": token}).status_code, 401)
        with patch.dict("os.environ", {"GEMINI_API_KEY": ""}):
            response = self.client.post("/analysis/api/daily-briefing", headers=self.bearer)
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json["error"], "gemini_not_configured")
        self.login()
        self.assertEqual(self.client.post("/analysis/api/daily-briefing").status_code, 400)
        with patch.dict("os.environ", {"GEMINI_API_KEY": ""}):
            response = self.client.post("/analysis/api/daily-briefing", headers={"X-CSRF-Token": self.token("/analysis")})
        self.assertEqual(response.status_code, 503)

    def test_clients_can_read_but_cannot_refresh(self):
        self.assertEqual(self.run_briefing().status_code, 200)
        self.login_reader()
        page = self.client.get("/analysis")
        self.assertEqual(page.status_code, 200)
        self.assertNotIn('id="refresh-market-news"', page.text)
        self.assertEqual(self.client.get("/analysis/briefing").status_code, 200)
        self.assertEqual(self.client.post("/analysis/api/daily-briefing", headers={"X-CSRF-Token": self.token("/analysis")}).status_code, 401)

    def login_reader(self):
        from portal.backend.database import get_db
        from werkzeug.security import generate_password_hash
        with self.app.app_context():
            db = get_db()
            db.execute("INSERT INTO clients(name,username,password_hash,password_changed) VALUES (?,?,?,1)",
                       ("Example client", "example", generate_password_hash("sample-client-password")))
            db.execute("INSERT INTO settings(key,value) VALUES ('analysis_client_access','on') ON CONFLICT(key) DO UPDATE SET value='on'")
            db.commit()
        response = self.client.post("/login", data={"csrf_token": self.token(), "login_type": "client", "identifier": "@example", "client_password": "sample-client-password"})
        self.assertEqual(response.status_code, 302)

    def test_reader_history_excludes_unpublished_rows_before_limit(self):
        from portal.backend import analysis_repository as repo
        from portal.backend.database import get_db

        def payload(name):
            return {"status": "complete", "window": {"from": "", "to": ""},
                    "market": {"summary": name}, "assets": {}, "items": {}}

        with self.app.app_context():
            repo.save_daily_briefing("published-example", "manual", "partial", payload("Published briefing"))
            for number in range(8):
                repo.save_daily_briefing(f"staged-{number}", "manual", "staged", payload("Pending briefing"))
                repo.save_daily_briefing(f"failed-{number}", "manual", "failed", payload("Failed briefing"))
            get_db().commit()
        self.login_reader()
        page = self.client.get("/analysis/briefing")
        self.assertIn("Published briefing", page.text)
        self.assertNotIn("Pending briefing", page.text)
        self.assertNotIn("Failed briefing", page.text)
        self.assertNotIn("id=staged-", page.text)
        self.assertNotIn("Manual update", page.text)
        self.assertEqual(self.client.get("/analysis/briefing?id=published-example").status_code, 200)
        for hidden in ("staged-7", "failed-7", "discarded"):
            self.assertEqual(self.client.get(f"/analysis/briefing?id={hidden}").status_code, 404)
        admin = self.app.test_client()
        admin_csrf = re.search(r'name="csrf-token" content="([^"]+)"', admin.get("/login").text).group(1)
        self.assertEqual(admin.post("/login", data={"csrf_token": admin_csrf, "login_type": "admin", "password": "sample-admin-test-password"}).status_code, 302)
        admin_page = admin.get("/analysis/briefing")
        self.assertIn("id=published-example", admin_page.text)
        self.assertNotIn("id=staged-", admin_page.text)

    def test_newer_live_story_replaces_outdated_numbers_even_when_ranked_lower(self):
        from portal.backend.briefing_archive import briefing_events

        rows = [{"key": str(n), "item_ids": ["N1"], "category": "markets", "title": f"Nifty falls {n}%",
                 "priority": 10 - n, "published_at": f"2026-12-14T0{n}:00:00+00:00",
                 "summary": f"Banks lost {n}% in the session."} for n in (1, 2)]
        groups = briefing_events({"briefing_id": "test", "important_news": {"events": rows},
                                  "items": {"N1": {"url": "https://example.org/live", "source": "Example"}}})
        event, = groups["markets"]
        self.assertEqual(event["title"], "Nifty falls 2%")
        self.assertEqual(event["summary"], "Banks lost 2% in the session.")
        self.assertFalse(event["details"])

    def test_legacy_google_bundle_shows_original_credit_without_title_echo(self):
        from portal.backend import analysis_repository as repo
        from portal.backend.daily_briefing import _briefing_diff_and_sources, asset_news
        from portal.backend.database import get_db
        from portal.backend.research_chat import load_research
        title = "Asia stocks rise as chipmakers rebound; AI concerns remain"
        raw = title + " – Investing.com"
        date = datetime.now(timezone.utc).isoformat()
        note = {"id": "eq_bls_polymers", "summary": "BusinessLine reported: " + raw, "label": "Neutral",
                "impact": "neutral", "item_ids": ["N1"], "evidence_format": "attributed_headlines_v1"}
        source = {"title": raw, "url": "https://news.google.com/story", "source_id": "gn_in_biz",
                  "source": "Google News India Business", "published_at": date}
        event = {"key": "chips", "title": raw, "category": "markets", "item_ids": ["N1"], "published_at": date,
                 "summary": title + " Investing.com Global stocks rise, euro stays near a 21-month low Reuters…"}
        payload = {"briefing_id": "asia", "status": "complete", "generated_at": date, "items": {
            "N1": source, "N2": {**source, "title": title, "source_id": "pub", "source": "Mint",
                                 "url": "https://example.org/copy"}},
            "market": {"summary": "Mint reported: " + raw, "key_items": [{"item_id": "N1"}],
                       "indices": {"idx_nifty50": {**note, "item_ids": ["N2"]}}},
            "assets": {"eq_bls_polymers": note}, "important_news": {"events": [event]}}
        with self.app.app_context():
            repo.save_daily_briefing("asia", "manual", "complete", payload)
            get_db().commit()
        self.login()
        for url in ("/analysis", "/analysis/briefing?id=asia", "/analysis/briefing"):
            html = self.client.get(url).text
            self.assertEqual(html.count(title), 1, url)
            self.assertIn("Investing.com", html)
            self.assertNotIn("euro stays", html)
            self.assertNotIn(raw, html)
            self.assertNotIn("reported:", html)
            self.assertNotIn("What this means for covered stories", html)
        stock_html = self.client.get("/analysis/eq_bls_polymers").text
        self.assertNotIn(title, stock_html)
        self.assertNotIn("News impact ·", stock_html)
        diff, sources = _briefing_diff_and_sources(None, payload)
        self.assertNotIn("reported:", str(diff))
        self.assertNotIn("euro stays", str(diff))
        self.assertEqual(sources[0]["source"], "Investing.com")
        self.assertEqual(asset_news(note["id"], payload)["context"], title + " — Investing.com")
        with self.app.test_request_context("/analysis"):
            research = load_research(note["id"], include_news=True)
            self.assertFalse(any(e.kind == "news" for e in research.evidence))
        self.assertEqual(source["title"], raw)

    def test_review_and_archive_render_legacy_news_once_with_extra_context(self):
        from portal.backend import analysis_repository as repo
        from portal.backend.database import get_db
        import json

        title = "Nifty reverses opening gains"
        raw = "Sensex today | Stock Market Live: " + title
        fact = "Banks accounted for most of the index decline."
        other = "Energy shares recovered in afternoon trading."
        date = datetime.now(timezone.utc).isoformat()
        event = {"key": "market", "item_ids": ["N1", "N2"], "category": "markets",
                 "published_at": date, "title": raw, "summary": fact, "report": [
                     {"publisher": "Example", "text": fact}, {"publisher": "Example", "text": other},
                     {"publisher": "Google News India Business", "text": raw + " Repeated ticker feed…"}]}
        old = "Example reported: " + raw
        payload = {"status": "complete", "generated_at": date, "market": {"summary": old,
                   "key_items": [{"item_id": "N1"}], "indices": {"idx_nifty50": {
                       "summary": old, "item_ids": ["N1"], "impact": "neutral", "label": "Neutral",
                       "evidence_format": "attributed_headlines_v1"}}},
                   "items": {"N1": {"url": "https://example.org/news", "title": raw, "source": "Example"},
                             "N2": {"url": "https://example.com/other", "title": raw, "source": "Other"}},
                   "important_news": {"events": [event]}, "assets": {}}
        with self.app.app_context():
            repo.save_daily_briefing("test-pub", "manual", "complete", payload)
            if repo.refresh_ledger_available():
                db = get_db()
                data = {"briefing": payload, "candidates": {}, "base": {}}
                db.execute("INSERT INTO analysis_refresh_runs(run_id,trigger,slot,created_at,updated_at,publication,payload) "
                           "VALUES (?, 'admin', 'manual', ?, ?, 'awaiting_review', ?)",
                           ("a" * 32, date, date, json.dumps(data)))
            get_db().commit()
        self.login()
        review = self.client.get("/analysis/admin/review").text.split("Unpublished preview")[1].split("Index outlook")[0]
        for html in (review, self.client.get("/analysis/briefing?id=test-pub").text,
                     self.client.get("/analysis/briefing").text):
            for value in (title, fact, other, "More context", "https://example.org/news", "https://example.com/other"):
                self.assertEqual(html.count(value), 1, value)
            self.assertNotIn("reported:", html)
            self.assertNotIn("Repeated ticker", html)
            self.assertNotIn("Stock Market Live", html)

    def test_archive_handles_ist_midnight_more_than_14_runs_and_publication(self):
        from datetime import timedelta
        from portal.backend import analysis_repository as repo
        from portal.backend.briefing_archive import archive_page
        from portal.backend.database import get_db

        today = datetime.now(timezone(timedelta(hours=5, minutes=30))).date()
        date_before = today - timedelta(days=1)
        after_midnight = datetime.combine(date_before, datetime.min.time(), timezone.utc) + timedelta(hours=18, minutes=30)
        prior = after_midnight - timedelta(minutes=1)
        payload = {"important_news": {"coverage": {"technology": "complete"}, "events": [
            {"key": "test-chip", "title": "Government approves new semiconductor campus",
             "category": "technology", "summary": "The project was approved.",
             "published_at": prior.isoformat(), "item_ids": ["N1"]}]},
            "items": {"N1": {"title": "Government approves new semiconductor campus",
                             "source": "Example", "url": "https://example.org/chips"}}}
        with self.app.app_context():
            for i in range(17):
                repo.save_daily_briefing(f"pub-{i}", "manual", "complete",
                    {**payload, "refresh": {"published_at": (after_midnight + timedelta(minutes=i)).isoformat()}})
            repo.save_daily_briefing("draft-hidden", "manual", "staged", payload)
            get_db().commit()
            days, _ = archive_page(today=today)
        self.assertEqual([row["date"] for row in days], [today, date_before])
        self.assertEqual(len(days[0]["updates"]), 17)
        self.assertFalse(days[0]["groups"]["technology"])
        self.assertEqual(len(days[1]["groups"]["technology"]), 1)
        self.login()
        page = self.client.get("/analysis/briefing")
        self.assertEqual(page.status_code, 200)
        self.assertEqual(page.text.count("Open this briefing"), 17)
        self.assertIn("Government approves new semiconductor campus", page.text)
        self.assertNotIn("draft-hidden", page.text)
        self.assertEqual(self.client.get("/analysis/briefing?id=draft-hidden").status_code, 404)

    def test_existing_refresh_still_available_before_ledger_migration(self):
        from portal.backend.database import get_db
        self.login()
        with self.app.app_context():
            db = get_db()
            db.execute("DROP TABLE analysis_refresh_runs")
            db.commit()
        self.assertEqual(self.client.get("/analysis").status_code, 200)
        response = self.client.post("/analysis/api/refresh-run", json={"slot": "pre_open"}, headers=self.bearer)
        self.assertEqual(response.json, {"error": "refresh_migration_required"})
        self.assertEqual(self.run_briefing().status_code, 200)

    def test_run_render_cooldown_and_resume(self):
        first = self.run_briefing()
        self.assertEqual(first.status_code, 200, first.text)
        self.assertEqual(first.json["status"], "complete")
        self.assertEqual(self.run_briefing().status_code, 429)
        resumed = self.run_briefing("?slot=manual&resume=1")
        self.assertEqual(resumed.status_code, 200)
        self.assertEqual(resumed.json["briefing_id"], first.json["briefing_id"])
        self.login()
        library = self.client.get("/analysis").text
        self.assertIn("RBI policy update", library)
        self.assertIn("Supportive", library)
        self.assertIn("https://example.org/rbi", library)
        self.assertNotIn("evil.example", library)
        self.assertNotIn("N999", library)
        story = self.client.get("/analysis/eq_bls_polymers").text
        self.assertNotIn("News impact ·", story)
        self.assertIn("Where could the price go from here?", story)
        page = self.client.get("/analysis/briefing")
        self.assertEqual(page.status_code, 200)
        self.assertIn("Daily market briefing", page.text)
        self.assertIn("https://example.org/rbi", page.text)
        self.assertNotIn("What this means for covered stories", page.text)
        for html in (library, story, page.text):
            self.assertNotRegex(html, r"<[^>]*\son[a-z]+\s*=")
        self.assertEqual(self.client.get("/analysis/briefing?id=not-real").status_code, 404)

    def test_missing_table_does_not_break_pages(self):
        from portal.backend.database import get_db
        self.login()
        with self.app.app_context():
            get_db().execute("DROP TABLE analysis_daily_briefings")
            get_db().commit()
        self.assertEqual(self.client.get("/analysis").status_code, 200)
        self.assertEqual(self.client.get("/analysis/briefing").status_code, 200)
        self.assertEqual(self.client.get("/analysis/eq_bls_polymers").status_code, 200)

    def test_deadline_failure_is_saved_and_can_resume(self):
        from portal.backend import analysis_repository as repo
        with patch("portal.backend.daily_briefing.BUDGET_SECONDS", 0):
            first = self.run_briefing()
        self.assertEqual(first.status_code, 503)
        self.assertTrue(first.json["failed"])
        with self.app.app_context():
            self.assertIsNotNone(repo.get_daily_briefing(first.json["briefing_id"], include_unpublished=True))
        resumed = self.run_briefing("?slot=manual&resume=1")
        self.assertEqual(resumed.status_code, 200)
        self.assertEqual(resumed.json["briefing_id"], first.json["briefing_id"])

    def test_bad_optional_discovery_is_reported_without_breaking_briefing(self):
        from portal.backend import analysis_repository as repo
        with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}), \
             patch("portal.backend.daily_briefing.collect_news", return_value=([self.item], {"rbi": "ok:1"})), \
             patch("portal.backend.daily_briefing.discover_gdelt", side_effect=AttributeError("invalid response")), \
             patch("stock_analysis.news.briefing.generate_json", side_effect=generate):
            response = self.client.post("/analysis/api/daily-briefing?slot=manual", headers=self.bearer)
        self.assertEqual(response.status_code, 200)
        with self.app.app_context():
            stored = repo.get_daily_briefing(response.json["briefing_id"])
        self.assertEqual(stored["sources_status"]["google_news"], "unavailable")

    def test_library_summary_uses_first_two_sentences(self):
        from portal.backend.daily_briefing import summary_lead
        self.assertEqual(summary_lead({"market": {"summary": "One. Two? Three!"}}), "One. Two?")
        self.assertEqual(summary_lead({"market": None}), "")
        self.assertEqual(summary_lead(None), "")

    def test_parts_and_invalid_slot(self):
        self.assertEqual(self.client.post("/analysis/api/daily-update?part=bogus", headers=self.bearer).status_code, 400)
        self.assertEqual(self.client.post("/analysis/api/daily-briefing?slot=bad", headers=self.bearer).status_code, 400)
        with patch("portal.backend.analysis_market.fetch_index_chart", return_value={"status": "unavailable"}), \
             patch("portal.backend.analysis_market.fetch_stock_candles", return_value={"status": "unavailable"}), \
             patch("stock_analysis.providers.public_data.discover_news", return_value=[]):
            response = self.client.post("/analysis/api/daily-update?part=all", headers=self.bearer)
        self.assertIn("indices_failed", response.json)
        self.assertEqual(response.json["part"], "all")

    def test_admin_briefing_is_staged_until_approved(self):
        self.login()
        with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}), \
             patch("portal.backend.daily_briefing.collect_news", return_value=([self.item], {"rbi": "ok:1"})), \
             patch("portal.backend.daily_briefing.discover_gdelt", return_value=[]), \
             patch("stock_analysis.news.briefing.generate_json", side_effect=generate):
            resp = self.client.post("/analysis/api/daily-briefing?slot=manual",
                                    headers={"X-CSRF-Token": self.token("/analysis")})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json["status"], "staged")
        # Not live yet.
        self.assertNotIn("RBI policy update", self.client.get("/analysis").text)
        self.assertNotIn("News impact ·", self.client.get("/analysis/eq_bls_polymers").text)
        review = self.client.get("/analysis/admin/review").text
        self.assertIn("https://example.org/rbi", review)
        self.assertIn("Preview briefing", review)
        self.assertIn("Unpublished preview", review)
        self.assertEqual(self.client.get(f"/analysis/briefing?id={resp.json['briefing_id']}").status_code, 404)
        self.client.post("/analysis/admin/review/approve-all",
                         data={"csrf_token": self.token("/analysis/admin/review")})
        self.assertIn("RBI policy update", self.client.get("/analysis").text)
        self.assertNotIn("News impact ·", self.client.get("/analysis/eq_bls_polymers").text)

    def test_combined_refresh_uses_staged_price_and_publishes_together(self):
        from portal.backend import analysis_repository as repo
        from portal.backend.database import get_db

        asset = "eq_bls_polymers"
        old = {"symbol": "BLSPOLY.NS", "last": {"date": "2026-12-10", "close": 100}}
        fresh = {**old, "last": {"date": "2026-12-11", "close": 105}, "unit": "₹ / share"}
        self.login()
        with self.app.app_context():
            repo.save_market_snapshot(asset, old)
            get_db().commit()
        headers = {"X-CSRF-Token": self.token("/analysis")}
        start = self.client.post("/analysis/api/refresh-run", headers=headers, json={"slot": "manual"})
        self.assertEqual(start.status_code, 200)
        run_id = start.json["run_id"]
        repeated = self.client.post("/analysis/api/refresh-run", headers=headers, json={"slot": "manual"})
        self.assertEqual(repeated.json["run_id"], run_id)
        with patch("portal.backend.analysis_market.build_feed_snapshot", return_value=fresh), \
             patch("portal.backend.analysis_market.fetch_index_chart", return_value={"status": "unavailable"}):
            for part in ("indices", "market"):
                self.client.post(f"/analysis/api/daily-update?part={part}&run_id={run_id}", headers=headers)

        def inspect_prompt(**kwargs):
            if "assets" in kwargs["schema"]["properties"]:
                self.assertIn("105.00", kwargs["prompt"])
            return generate(**kwargs)

        with patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}), \
             patch("portal.backend.daily_briefing.collect_news", return_value=([self.item], {"rbi": "ok:1"})), \
             patch("portal.backend.daily_briefing.discover_gdelt", return_value=[]), \
             patch("stock_analysis.news.briefing.generate_json", side_effect=inspect_prompt):
            candidate = self.client.post(f"/analysis/api/daily-briefing?slot=manual&run_id={run_id}", headers=headers)
        self.assertEqual(candidate.json["publication"], "awaiting_review")
        page = self.client.get("/analysis/admin/review")
        self.assertEqual(page.status_code, 200)
        self.assertIn("no-store", page.headers["Cache-Control"])
        for label in ("Preview briefing", "Index outlook",
                      "Staged market prices", "Published close", "Proposed close", "₹105.00", "BLS Polymers"):
            self.assertIn(label, page.text)
        self.assertNotIn("What this means for covered stories", page.text)
        self.assertEqual(self.client.get(f"/analysis/briefing?id={run_id}").status_code, 404)
        self.assertNotEqual(self.app.test_client().get("/analysis/admin/review").status_code, 200)
        with self.app.app_context():
            self.assertEqual(repo.get_market_snapshot(asset)["last"]["close"], 100)
            self.assertIsNone(repo.get_latest_daily_briefing())
        approved = self.client.post(f"/analysis/admin/review/run/{run_id}/approve", headers=headers, json={})
        self.assertEqual(approved.status_code, 200)
        with self.app.app_context():
            self.assertEqual(repo.get_market_snapshot(asset)["last"]["close"], 105)
            self.assertIsNotNone(repo.get_latest_daily_briefing())

    def test_refresh_run_rejects_stale_review_after_price_update(self):
        from portal.backend import analysis_repository as repo
        from portal.backend.database import get_db
        from portal.backend.research_refresh import start, resume, review

        asset_id = "eq_bls_polymers"
        old = {"symbol": "BLSPOLY.NS", "last": {"date": "2026-12-10", "close": 100}}
        with self.app.app_context():
            repo.save_market_snapshot(asset_id, old)
            get_db().commit()
            run, _ = start("manual", "admin")
            get_db().commit()
            candidate = {**old, "last": {"date": "2026-12-11", "close": 105}}
            with patch("portal.backend.analysis_market.build_feed_snapshot", return_value=candidate):
                resume(run["run_id"], "admin", "market")
            with patch.dict("os.environ", {"GEMINI_API_KEY": ""}):
                response, _ = resume(run["run_id"], "admin", "briefing")
            self.assertEqual(response["publication"], "awaiting_review")
            self.assertEqual(response["error"], "gemini_not_configured")
            self.assertEqual(repo.get_market_snapshot(asset_id)["last"]["close"], 100)
            repo.save_market_snapshot(asset_id, {**old, "last": {"date": "2026-12-12", "close": 107}})
            get_db().commit()
            rejected, code = review(run["run_id"], approve=True)
            self.assertEqual(code, 409)
            self.assertEqual(rejected["error"], "newer_data_available")
            get_db().rollback()
            self.assertEqual(repo.get_market_snapshot(asset_id)["last"]["close"], 107)
            self.assertEqual(review(run["run_id"], approve=False)[0]["publication"], "discarded")
            get_db().commit()
            self.assertIsNone(repo.get_latest_daily_briefing())

    def test_four_sections_up_to_eight_stories_and_no_stock_news_in_indices(self):
        from portal.backend import analysis_repository as repo
        from portal.backend.database import get_db

        now = datetime.now(timezone.utc).isoformat()
        events = []
        items = {}
        for sec, label in (("india", "India"), ("world", "World"), ("markets", "Markets"), ("technology", "Technology")):
            for n in range(1, 9):
                iid = f"{sec}_{n}"
                title = f"{label} briefing story {n}"
                items[iid] = {"title": title, "url": f"https://example.org/{iid}", "source": "Publisher", "published_at": now}
                events.append({"key": iid, "category": sec, "title": title, "published_at": now,
                               "summary": f"Concrete detail {n} for {label}.", "item_ids": [iid], "priority": 20 - n})
        items["stock_bad"] = {"title": "HDFC Bank shares fall 2%", "url": "https://example.org/hdfc",
                              "source": "Example", "published_at": now}
        items["mcx_good"] = {"title": "MCX silver hits a record high", "url": "https://example.org/silver",
                             "source": "ET Commodities", "published_at": now}
        payload = {
            "status": "complete",
            "generated_at": now,
            "items": items,
            "market": {
                "summary": "",
                "key_items": [{"item_id": "mcx_good"}, {"item_id": "stock_bad"}],
                "indices": {
                    "idx_nifty50": {"id": "idx_nifty50", "impact": "positive", "label": "Supportive",
                                    "summary": "Bullion rally lifts sentiment.", "item_ids": ["mcx_good"]},
                    "idx_banknifty": {"id": "idx_banknifty", "impact": "negative", "label": "Headwind",
                                      "summary": "Lender drop.", "item_ids": ["stock_bad"]},
                },
            },
            "important_news": {"events": events, "coverage": {
                "india": "complete", "world": "complete", "markets": "complete", "technology": "complete",
            }},
            "assets": {},
        }
        with self.app.app_context():
            repo.save_daily_briefing("four-sec", "manual", "complete", payload)
            get_db().commit()
        self.login_reader()
        index_html = self.client.get("/analysis").text
        for sec_label in ("India", "World", "Markets", "Technology"):
            self.assertIn(sec_label, index_html)
        self.assertIn("MCX silver hits a record high", index_html)
        self.assertNotIn("HDFC Bank shares fall 2%", index_html)
        self.assertNotIn("Manual update", index_html)

        briefing_html = self.client.get("/analysis/briefing").text
        self.assertIn("analysis-story.css?v=23", briefing_html)
        self.assertIn('class="briefing-section-group"', briefing_html)
        self.assertIn('class="briefing-section-head"', briefing_html)
        self.assertIn("8 stories", briefing_html)
        self.assertNotIn("Manual update", briefing_html)
        self.assertNotIn("Partial coverage", briefing_html)
        self.assertNotIn('class="briefing-updates"', briefing_html)
        self.assertIn('href="https://example.org/silver" target="_blank" rel="noopener noreferrer"', briefing_html)
        for sec, label in (("india", "India"), ("world", "World"), ("markets", "Markets"), ("technology", "Technology")):
            for n in range(1, 9):
                self.assertIn(f"{label} briefing story {n}", briefing_html)
        selected_html = self.client.get("/analysis/briefing?id=four-sec").text
        self.assertIn('class="briefing-section-group"', selected_html)
        self.assertIn("8 stories", selected_html)
        self.assertNotIn("Manual update", selected_html)
        self.assertIn("MCX silver hits a record high", briefing_html)
        self.assertNotIn("HDFC Bank shares fall 2%", briefing_html)
        self.assertNotIn("What this means for covered stories", briefing_html)
