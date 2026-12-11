import io
import os
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

from openpyxl import Workbook, load_workbook
from PIL import Image
from werkzeug.security import generate_password_hash

from portal.backend.database import get_db
from portal.backend.web import create_app
from portal.trade_parser import pair_orders


class SubmissionTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        with patch.dict(os.environ, {}, clear=True):
            self.app = create_app({"TESTING": True, "SECRET_KEY": "s" * 40,
                                   "DATABASE": str(root / "test.db"), "UPLOAD_DIR": str(root / "uploads"),
                                   "ADMIN_PASSWORD": "test-admin-password"})
        self.admin = self.app.test_client()
        self.client = self.app.test_client()
        self.guest = self.app.test_client()
        self.login(self.admin, {"password": "test-admin-password", "login_type": "admin"})
        self.query("INSERT INTO clients(name, phone, username, password_hash) VALUES (?,?,?,?)",
                   ("Sample Client", "9000000001", "sample", generate_password_hash("test-client-password")))
        self.login(self.client, {"client_password": "test-client-password", "login_type": "client", "identifier": "sample"})
        self.admin.get("/settings")
        self.link = self.query("SELECT value FROM settings WHERE key='upload_token'")[0]["value"]
        self.assertEqual(self.guest.get("/submit/" + self.link).status_code, 200)
        self.payload = {"name": "Guest Name", "phone": "9000000001", "submission_id": str(uuid.uuid4()),
                        "rows": [{"stock": "EXAMPLE", "quantity": "2", "buy_price": "10", "buy_date": "2025-01-01"}]}

    def query(self, sql, params=()):
        with self.app.app_context():
            db = get_db()
            rows = db.execute(sql, params).fetchall()
            db.commit()
            return rows

    def csrf(self, browser):
        with browser.session_transaction() as state:
            return state["_csrf"]

    def login(self, browser, data):
        browser.get("/login")
        self.assertEqual(browser.post("/login", data={**data, "csrf_token": self.csrf(browser)}).status_code, 302)
        browser.get("/")

    def submit(self, browser, data):
        return browser.post("/api/submit", json=data, headers={"X-CSRF-Token": self.csrf(browser)})

    def test_guest_review_replay_and_evidence_ownership(self):
        png = io.BytesIO()
        Image.new("RGB", (20, 10), "green").save(png, "PNG")
        content = png.getvalue()
        headers = {"X-CSRF-Token": self.csrf(self.guest)}
        ticket = self.guest.post("/api/uploads/sign", json={"portal_token": self.link, "filename": "proof.png",
                                 "content_type": "image/png", "size": len(content)}, headers=headers).get_json()
        response = self.guest.put(ticket["upload_url"], data=content, headers=ticket["headers"])
        self.assertEqual(response.status_code, 204)
        data = {**self.payload, "portal_token": self.link, "images": [{k: ticket[k] for k in ("path", "receipt")}]}
        for _ in range(2):
            self.assertTrue(self.submit(self.guest, data).get_json()["pending_review"])
        self.assertEqual(self.query("SELECT id FROM trades"), [])
        self.assertEqual(len(self.query("SELECT id FROM uploads")), 1)
        self.assertEqual(self.submit(self.guest, {**data, "name": "Corrected name"}).status_code, 409)
        file_url = "/uploads/file/" + ticket["path"]
        with self.admin.get(file_url) as response:
            self.assertEqual(response.data, content)
        self.assertEqual(self.client.get(file_url).status_code, 404)
        self.assertIn("Awaiting review", self.admin.get("/uploads").text)
        args = {"csrf_token": self.csrf(self.admin), "client_id": "1"}
        self.assertEqual(self.admin.post("/uploads/1/approve", data=args).status_code, 302)
        self.assertEqual(self.admin.post("/uploads/1/approve", data=args).status_code, 409)
        self.assertEqual(self.query("SELECT client_id,quantity FROM trades"), [{"client_id": 1, "quantity": 2}])
        with self.client.get(file_url) as response:
            self.assertEqual(response.data, content)
        self.assertEqual(self.guest.get(file_url).status_code, 401)

    def test_review_new_ledger_and_rejection(self):
        data = {**self.payload, "portal_token": self.link}
        self.submit(self.guest, data)
        args = {"client_id": "new", "csrf_token": self.csrf(self.admin)}
        self.assertEqual(self.admin.post("/uploads/1/approve", data=args).status_code, 400)
        self.assertEqual(self.query("SELECT review_status FROM uploads")[0]["review_status"], "pending")
        self.assertEqual(self.admin.post("/uploads/1/reject", data=args).status_code, 302)
        self.assertEqual(self.submit(self.guest, data).status_code, 409)
        self.assertEqual(self.query("SELECT id FROM trades"), [])
        self.submit(self.guest, {**data, "phone": "9000000002", "submission_id": str(uuid.uuid4())})
        self.assertEqual(self.admin.post("/uploads/2/approve", data=args).status_code, 302)
        self.assertEqual(self.query("SELECT client_id FROM trades")[0]["client_id"], 2)

    def test_signed_in_upload_uses_session_identity_and_fifo(self):
        self.assertEqual(self.client.get("/upload").status_code, 200)
        rows = self.payload["rows"] + [{"stock": "EXAMPLE", "sell_price": "12", "sell_date": "2025-01-02", "quantity": 1}]
        response = self.submit(self.client, {**self.payload, "rows": rows, "phone": "9000000002"})
        self.assertFalse(response.get_json()["pending_review"])
        self.assertEqual(self.query("SELECT client_id,client_name FROM uploads"),
                         [{"client_id": 1, "client_name": "Sample Client"}])
        self.assertEqual(self.query("SELECT quantity FROM client_shares"), [{"quantity": 1}])
        self.assertEqual(self.query("SELECT amount FROM funds"), [{"amount": 2}])

    def test_signed_in_upload_partial_sell_with_different_buy_price_applies_fifo(self):
        self.assertEqual(self.client.get("/upload").status_code, 200)
        # Client holds 1500 shares across two lots (avg buy = 110) and uploads a 750-share sell with buy_price=100
        setup_rows = [
            {"stock": "EXAMPLE", "quantity": "750", "buy_price": "100", "buy_date": "2025-01-01"},
            {"stock": "EXAMPLE", "quantity": "750", "buy_price": "120", "buy_date": "2025-01-02"},
        ]
        res1 = self.submit(self.client, {**self.payload, "rows": setup_rows})
        self.assertEqual(res1.status_code, 200)
        self.assertEqual(self.query("SELECT quantity, buy_price FROM client_shares"), [{"quantity": 1500, "buy_price": 110}])

        sell_rows = [{
            "stock": "EXAMPLE", "quantity": "750",
            "buy_price": "100", "sell_price": "130",
            "buy_date": "2025-01-01", "sell_date": "2025-01-10",
        }]
        res2 = self.submit(self.client, {**self.payload, "submission_id": str(uuid.uuid4()), "rows": sell_rows})
        self.assertEqual(res2.status_code, 200)
        # Holdings must drop from 1500 to 750 (remaining lot @ 120), NOT stay at 1500
        self.assertEqual(self.query("SELECT quantity, buy_price FROM client_shares"), [{"quantity": 750, "buy_price": 120}])
        self.assertEqual(self.query("SELECT quantity, buy_price, sell_price FROM trades WHERE sell_price IS NOT NULL"),
                         [{"quantity": 750, "buy_price": 100, "sell_price": 130}])

    def test_workbook_round_trip_and_atomic_validation(self):
        download = self.admin.get("/export/template.xlsx")
        self.assertEqual(download.status_code, 200)
        wb = load_workbook(io.BytesIO(download.data))
        wb.active.append(["Sample Client", "OTHER", 0, 10, None, "2025-01-01"])
        def upload():
            stream = io.BytesIO()
            wb.save(stream)
            stream.seek(0)
            return self.admin.post("/import", data={"csrf_token": self.csrf(self.admin), "file": (stream, "test.xlsx")})
        self.assertEqual(upload().status_code, 400)
        self.assertEqual(self.query("SELECT id FROM trades"), [])
        wb.active.delete_rows(3)
        wb.active["I2"] = "=reviewed"
        wb.active["I2"].data_type = "s"
        self.assertEqual(upload().status_code, 302)
        wb.close()
        with self.admin.get("/export/trades.xlsx") as response:
            result = load_workbook(io.BytesIO(response.data))
        self.assertEqual(result.sheetnames, ["Trades", "Summary", "Payments"])
        self.assertEqual(result.active["O2"].value, "=reviewed")
        self.assertEqual(result.active["O2"].data_type, "s")
        result.close()

    def test_parser_matches_only_compatible_orders(self):
        buy = {"side": "buy", "symbol": "SAMPLE", "price": 10, "qty": 2, "date": "2025-01-01"}
        sell = {**buy, "side": "sell", "price": 12, "date": "2025-01-02"}
        self.assertEqual(len(pair_orders([sell, buy])), 1)
        self.assertEqual(len(pair_orders([buy, {**sell, "symbol": "OTHER"}])), 2)
        rows = pair_orders([{**buy, "qty": None}, {**sell, "qty": None}])
        self.assertEqual(len(rows), 2)
