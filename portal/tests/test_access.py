import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from werkzeug.security import check_password_hash, generate_password_hash

from portal.backend.database import get_db
from portal.backend.web import create_app, payment_signer


class AccessTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.app = create_app({
            "TESTING": True, "BACKEND_MODE": "local", "PRODUCTION": False,
            "DATABASE": str(Path(temp.name) / "ledger.db"), "UPLOAD_DIR": temp.name,
            "ADMIN_PASSWORD": "sample-admin-test-password", "ADMIN_PASSWORD_HASH": "",
            "SECRET_KEY": "s" * 48, "SESSION_COOKIE_SECURE": False, "CRON_SECRET": "test-scheduler",
        })
        self.admin = self.app.test_client()
        self.client = self.app.test_client()
        with self.app.app_context():
            db = get_db()
            db.execute("INSERT INTO clients(name,username,password_hash) VALUES (?,?,?)",
                       ("A client", "sample", generate_password_hash("sample-client-test-password")))
            db.commit()

    def execute(self, sql, params=()):
        with self.app.app_context():
            db = get_db()
            result = db.execute(sql, params)
            rows = result.fetchall() if result.cursor.description else []
            db.commit()
            return rows

    def token(self, browser, page):
        response = browser.get(page)
        self.assertEqual(response.status_code, 200, page)
        match = re.search(r'name="csrf_token" value="([^"]+)"', response.text)
        self.assertIsNotNone(match, page)
        return match[1]

    def login(self, browser, role):
        data = {"password": "sample-admin-test-password"} if role == "admin" else {
            "identifier": "@sample", "client_password": "sample-client-test-password",
        }
        data.update(csrf_token=self.token(browser, "/login"), login_type=role)
        response = browser.post("/login", data=data)
        self.assertEqual(response.status_code, 302)
        return response

    def test_admin_access_link_rotation_and_csrf(self):
        self.assertEqual(self.admin.post("/login", data={"password": "sample-admin-test-password"}).status_code, 400)
        self.login(self.admin, "admin")
        csrf = self.token(self.admin, "/settings")
        old = self.execute("SELECT value FROM settings WHERE key='upload_token'")[0]["value"]
        self.assertNotIn(old, self.client.get("/login").text)
        self.assertTrue(self.client.get("/go").location.endswith("/login"))
        self.assertEqual(self.client.get("/submit/" + old).status_code, 200)
        self.assertEqual(self.admin.post("/settings/rotate-link", data={"csrf_token": csrf}).status_code, 302)
        self.assertEqual(self.client.get("/submit/" + old).status_code, 404)

    def test_revocation_after_admin_password_reset_and_logout(self):
        self.login(self.admin, "admin")
        self.login(self.client, "client")
        self.assertEqual(self.client.get("/portal").status_code, 200)
        csrf = self.token(self.admin, "/settings")
        new_pwd = "a-new-temporary-passphrase"
        reset = self.admin.post("/clients/1/set-password", data={"csrf_token": csrf, "client_password": new_pwd})
        self.assertEqual(reset.status_code, 302)
        row = self.execute("SELECT password_hash,password_plain FROM clients WHERE id=1")[0]
        self.assertIsNone(row["password_plain"])
        self.assertTrue(check_password_hash(row["password_hash"], new_pwd))
        self.assertNotIn(new_pwd, self.admin.get("/clients/1").text)
        self.assertEqual(self.client.get("/portal").status_code, 302)
        self.assertEqual(self.admin.post("/logout", data={"csrf_token": csrf}).status_code, 302)
        self.assertEqual(self.admin.get("/settings").status_code, 302)
        self.assertEqual(len(self.execute("SELECT * FROM auth_sessions")), 1)

    def test_client_personal_password_and_status(self):
        self.login(self.client, "client")
        csrf = self.token(self.client, "/portal")
        data = {"csrf_token": csrf, "current_password": "sample-client-test-password",
                "new_password": "personal-passphrase", "confirm_password": "personal-passphrase"}
        response = self.client.post("/portal/password/update", data=data)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get("/portal").status_code, 200)
        self.assertEqual(self.execute("SELECT password_changed FROM clients")[0]["password_changed"], 1)
        self.execute("UPDATE clients SET active=0")
        self.assertEqual(self.client.get("/api/live-quotes").status_code, 401)

    def test_cron_and_market_data(self):
        self.assertEqual(self.client.get("/api/cron/update-prices").status_code, 401)
        self.assertEqual(self.client.get("/api/live-quotes").status_code, 401)
        with patch("portal.backend.web.update_all_stock_prices", return_value={"updated": [], "failed": []}) as update:
            r = self.client.post("/api/cron/update-prices", headers={"Authorization": "Bearer test-scheduler"})
            self.assertTrue(r.get_json()["ok"])
            update.assert_called_once()
        self.login(self.admin, "admin")
        self.assertEqual(self.admin.get("/api/update-prices").status_code, 405)
        csrf = self.token(self.admin, "/settings")
        self.assertTrue(self.admin.post("/api/update-prices", data={"csrf_token": csrf}).get_json()["ok"])

    def test_payment_reports_require_admin_confirmation(self):
        self.execute("""INSERT INTO trades(client_id,stock,buy_price,sell_price,quantity,buy_date,sell_date)
                        VALUES (1,'SAMPLE',10,30,5,'2026-10-01','2026-10-02')""")
        with self.app.app_context():
            link = "/pay/" + payment_signer().dumps(1)
        csrf = self.token(self.client, link)
        with patch.dict("os.environ", {"ADMIN_EMAIL": ""}):
            for _ in range(2):
                self.assertEqual(self.client.post(link, data={"csrf_token": csrf}).status_code, 302)
        self.assertFalse(self.execute("SELECT * FROM payments"))
        reports = self.execute("SELECT * FROM payment_reports")
        self.assertEqual(len(reports), 1)
        self.assertEqual(reports[0]["amount"], 10)
        self.login(self.admin, "admin")
        csrf = self.token(self.admin, "/payments")
        path = "/payments/reports/" + reports[0]["id"] + "/review"
        form = {"csrf_token": csrf, "decision": "confirm"}
        self.assertEqual(self.admin.post(path, data=form).status_code, 302)
        self.assertEqual(self.admin.post(path, data=form).status_code, 400)
        self.assertEqual(self.execute("SELECT amount FROM payments"), [{"amount": 10}])

    def test_sessions_last_30_days_and_slide_on_activity(self):
        import time
        from datetime import datetime, timedelta, timezone
        from email.utils import parsedate_to_datetime

        self.assertEqual(self.app.permanent_session_lifetime, timedelta(days=30))
        self.assertTrue(self.app.config["SESSION_REFRESH_EACH_REQUEST"])

        def _cookie_expires_seconds(resp):
            raw = " ".join(resp.headers.getlist("Set-Cookie"))
            m = re.search(r"Expires=([^;]+)", raw, re.I)
            self.assertIsNotNone(m, raw)
            exp_dt = parsedate_to_datetime(m.group(1)).astimezone(timezone.utc)
            return (exp_dt - datetime.now(timezone.utc)).total_seconds()

        login_resp = self.login(self.client, "client")
        self.assertGreater(_cookie_expires_seconds(login_resp), 29 * 86400)

        rows = self.execute("SELECT token_hash, expires_at FROM auth_sessions")
        self.assertEqual(len(rows), 1)
        now = int(time.time())
        self.assertGreater(rows[0]["expires_at"], now + 29 * 86400)

        # Simulate aging the session past 24 hours (e.g., 10 days remaining): next request slides both DB & cookie out to 30 days
        self.execute("UPDATE auth_sessions SET expires_at=?", (now + 10 * 86400,))
        visit = self.client.get("/portal")
        self.assertEqual(visit.status_code, 200)
        self.assertGreater(_cookie_expires_seconds(visit), 29 * 86400)
        renewed = self.execute("SELECT expires_at FROM auth_sessions")[0]["expires_at"]
        self.assertGreater(renewed, now + 29 * 86400)

        # Past expiry still forces logout cleanly
        self.execute("UPDATE auth_sessions SET expires_at=?", (now - 10,))
        expired_visit = self.client.get("/portal")
        self.assertEqual(expired_visit.status_code, 302)
        self.assertIn("/login", expired_visit.location)

    def test_new_client_default_password_client1234_onboarding_and_change(self):
        self.login(self.admin, "admin")
        csrf = self.token(self.admin, "/clients")
        add_resp = self.admin.post("/clients", data={
            "csrf_token": csrf,
            "name": "Fresh Default Client",
            "phone": "9812345678",
            "username": "freshdefault",
        })
        self.assertEqual(add_resp.status_code, 302)
        row = self.execute("SELECT id, password_hash, password_plain, password_changed FROM clients WHERE username='freshdefault'")[0]
        self.assertIsNone(row["password_plain"])
        self.assertEqual(row["password_changed"], 0)
        self.assertTrue(check_password_hash(row["password_hash"], "Client@1234"))

        new_browser = self.app.test_client()
        login_csrf = self.token(new_browser, "/login")
        first_login = new_browser.post("/login", data={
            "csrf_token": login_csrf,
            "login_type": "client",
            "identifier": "@freshdefault",
            "client_password": "Client@1234",
        })
        self.assertEqual(first_login.status_code, 302)
        portal_page = new_browser.get("/portal")
        self.assertEqual(portal_page.status_code, 200)
        self.assertIn("First Login: Update Your Password", portal_page.text)

        # Client cannot keep Client@1234 as their permanent personal password
        portal_csrf = self.token(new_browser, "/portal")
        rejected = new_browser.post("/portal/password/update", data={
            "csrf_token": portal_csrf,
            "current_password": "Client@1234",
            "new_password": "Client@1234",
            "confirm_password": "Client@1234",
        })
        self.assertEqual(rejected.status_code, 302)
        self.assertEqual(self.execute("SELECT password_changed FROM clients WHERE id=?", (row["id"],))[0]["password_changed"], 0)

        # Updating to a personal passphrase completes onboarding and invalidates Client@1234
        updated = new_browser.post("/portal/password/update", data={
            "csrf_token": portal_csrf,
            "current_password": "Client@1234",
            "new_password": "PersonalClient#2026",
            "confirm_password": "PersonalClient#2026",
        })
        self.assertEqual(updated.status_code, 302)
        self.assertEqual(self.execute("SELECT password_changed FROM clients WHERE id=?", (row["id"],))[0]["password_changed"], 1)

        logout_csrf = self.token(new_browser, "/portal")
        new_browser.post("/logout", data={"csrf_token": logout_csrf})
        stale_login = new_browser.post("/login", data={
            "csrf_token": self.token(new_browser, "/login"),
            "login_type": "client",
            "identifier": "@freshdefault",
            "client_password": "Client@1234",
        })
        self.assertEqual(stale_login.status_code, 401)
