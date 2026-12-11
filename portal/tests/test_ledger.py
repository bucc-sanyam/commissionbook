import os
import sqlite3
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from werkzeug.security import generate_password_hash

from portal.backend.database import get_db, init_local
from portal.backend.web import aggregate_clients_sql, create_app, invalidate_stock_caches, query_trades, summarize


class LedgerTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        database = str(Path(directory.name) / "ledger.sqlite")
        with patch.dict(os.environ, {}, clear=True):
            self.app = create_app({
                "TESTING": True, "BACKEND_MODE": "local", "DATABASE": database,
                "UPLOAD_DIR": directory.name, "SECRET_KEY": "synthetic-test-key",
                "ADMIN_PASSWORD": "SyntheticAdminPass", "PUBLIC_BASE_URL": "http://localhost",
            })
        invalidate_stock_caches()
        with self.app.app_context():
            db = get_db()
            for cid, name in [(1, "First account"), (2, "Second account"), (11, "Independent account")]:
                db.execute("INSERT INTO clients(id,name,password_hash) VALUES(?,?,?)",
                           (cid, name, generate_password_hash("SyntheticClientPass")))
            db.commit()
        self.admin = self.login()
        self.client = self.login("First account")

    def login(self, name=None):
        browser = self.app.test_client()
        self.assertEqual(browser.get("/login").status_code, 200)
        form = {"login_type": "client", "client_password": "SyntheticClientPass", "identifier": name} if name else {
            "login_type": "admin", "password": "SyntheticAdminPass"}
        self.assertEqual(self.post(browser, "/login", form).status_code, 302)
        return browser

    def post(self, browser, url, form=None):
        with browser.session_transaction() as state:
            token = state.setdefault("_csrf", "synthetic-form-token")
        return browser.post(url, data={"csrf_token": token, **(form or {})})

    def rows(self, sql, params=()):
        with self.app.app_context():
            return get_db().execute(sql, params).fetchall()

    def trade(self, **values):
        form = {"client_name": "First account", "stock": "EXAMPLE", "quantity": "1",
                "buy_price": "10", "buy_date": "2025-01-01", **values}
        self.assertEqual(self.post(self.admin, "/trades/new", form).status_code, 302)
        return self.rows("SELECT MAX(id) AS id FROM trades")[0]["id"]

    def test_sell_broadcast_reaches_clients_without_holdings(self):
        self.trade()
        non_holder = self.login("Second account")
        with patch("portal.backend.web.send_notifications", return_value=2) as send:
            response = self.post(self.admin, "/alerts/new", {
                "action": "SELL", "stock": "EXAMPLE", "client_id": "all", "send_push": "1",
            })
        self.assertEqual(response.status_code, 302)
        send.assert_called_once()
        self.assertIsNone(send.call_args.args[2])
        aid = self.rows("SELECT id FROM client_alerts")[0]["id"]
        alert_markup = f'id="alert-item-{aid}"'
        self.assertIn(alert_markup, self.client.get("/portal").text)
        self.assertIn(alert_markup, non_holder.get("/portal").text)
        self.assertEqual(self.post(non_holder, f"/api/alerts/{aid}/acknowledge").status_code, 200)
        self.assertNotIn(alert_markup, non_holder.get("/portal").text)
        self.assertIn("1/3 Acked", self.admin.get("/alerts").text)

    def test_admin_client_summary_totals_unrealized_pnl(self):
        self.trade(quantity="2")
        self.trade(stock="LOSS", buy_price="20")
        self.trade(stock="UNPRICED")
        self.trade(stock="CLOSED", quantity="10", sell_price="15", sell_date="2025-01-02")
        with patch("portal.backend.web.get_cached_prices", return_value={
            "EXAMPLE": {"current_price": Decimal("15")},
            "LOSS": {"current_price": Decimal("18")},
        }):
            page = self.admin.get("/clients/1")
        self.assertEqual(page.status_code, 200)
        summary = page.text.split('class="kpi-grid dashboard-statement client-statement"', 1)[1]
        summary = summary.split("</section>\n</div>", 1)[0]
        self.assertIn("Unrealized P&amp;L", summary)
        self.assertIn("+₹8.00", summary)
        self.assertIn("Priced holdings only", summary)
        self.assertEqual(self.client.get("/clients/1").status_code, 302)

    def test_fractional_fifo_mixed_funding_and_sell_at_zero(self):
        self.trade(quantity="1.75", deduct_from_funds="1")
        self.trade(quantity="0.75", buy_price="20")
        self.assertEqual(self.post(self.admin, "/funds", {
            "client_id": "1", "amount": "100", "added_on": "2025-01-01",
        }).status_code, 302)
        page = self.client.get("/portal")
        self.assertEqual(page.status_code, 200)
        self.assertIn("82.50", page.get_data(as_text=True))
        hid = self.rows("SELECT id,quantity FROM client_shares")[0]
        self.assertEqual(hid["quantity"], 2.5)
        sale = self.post(self.admin, f"/clients/1/shares/{hid['id']}/sell", {
            "quantity": "0.5", "sell_price": "20", "sell_date": "2025-01-05"})
        self.assertEqual(sale.status_code, 302)
        self.assertEqual(self.rows("SELECT quantity FROM trades WHERE sell_price=20"), [{"quantity": 0.5}])
        self.assertEqual(self.rows("SELECT amount FROM funds WHERE trade_id IS NOT NULL"), [{"amount": 5}])
        self.assertEqual(self.rows("SELECT quantity FROM client_shares"), [{"quantity": 2}])
        first_lot = self.rows("SELECT id FROM trades WHERE buy_price=10 AND sell_price IS NULL")[0]["id"]
        self.assertEqual(self.post(self.admin, f"/trades/{first_lot}/close", {
            "sell_price": "0", "sell_date": "2025-01-06"}).status_code, 302)
        self.assertEqual(self.rows("SELECT quantity FROM client_shares"), [{"quantity": 0.75}])
        self.assertEqual(self.rows("SELECT amount FROM funds WHERE trade_id=?", (first_lot,)), [{"amount": -12.5}])

    def test_realized_posting_tracks_corrections_and_cascade_only(self):
        tid = self.trade(quantity="2", sell_price="15", sell_date="2025-01-02")
        self.assertEqual(self.post(self.admin, "/funds", {
            "client_id": "1", "amount": "75", "added_on": "2025-01-02", "notes": f"Manual note about [Trade #{tid}]",
        }).status_code, 302)
        form = {"client_name": "Second account", "stock": "EXAMPLE", "quantity": "2", "buy_price": "10",
                "buy_date": "2025-01-01", "sell_price": "20", "sell_date": "2025-01-02"}
        for _ in range(2):
            self.assertEqual(self.post(self.admin, f"/trades/{tid}/edit", form).status_code, 302)
        self.assertEqual(self.rows("SELECT client_id,amount FROM funds WHERE trade_id=?", (tid,)),
                         [{"client_id": 2, "amount": 20}])
        self.assertEqual(self.post(self.admin, f"/trades/{tid}/delete").status_code, 302)
        self.assertEqual(self.rows("SELECT client_id,amount FROM funds"), [{"client_id": 1, "amount": 75}])

    def test_merge_preserves_balances_lots_private_alerts_and_receipts(self):
        self.trade(quantity="3")
        self.trade(client_name="Second account", quantity="2")
        self.assertEqual(self.post(self.admin, "/payments", {
            "client_id": "1", "amount": "3", "paid_on": "2025-01-01",
        }).status_code, 302)
        self.assertEqual(self.post(self.admin, "/funds", {
            "client_id": "1", "amount": "50", "added_on": "2025-01-01",
        }).status_code, 302)
        self.assertEqual(self.post(self.admin, "/alerts/new", {
            "action": "BUY", "stock": "EXAMPLE", "client_id": "1",
        }).status_code, 302)
        aid = self.rows("SELECT id FROM client_alerts")[0]["id"]
        self.assertEqual(self.post(self.client, f"/api/alerts/{aid}/acknowledge").status_code, 200)
        with self.app.app_context():
            db = get_db()
            db.execute("INSERT INTO client_shares(client_id,stock,buy_price,quantity) VALUES (1,'DIRECT',5,2)")
            db.execute("INSERT INTO uploads(client_id,client_name) VALUES (1,'First account')")
            db.commit()
        self.assertEqual(self.post(self.admin, "/clients/1/merge", {"target_id": "2"}).status_code, 302)
        for table in ("trades", "funds", "payments", "client_alerts", "client_alert_views", "uploads"):
            self.assertEqual(self.rows(f"SELECT DISTINCT client_id FROM {table}"), [{"client_id": 2}])
        self.assertEqual(self.rows("SELECT stock,quantity FROM client_shares ORDER BY stock"),
                         [{"stock": "DIRECT", "quantity": 2}, {"stock": "EXAMPLE", "quantity": 5}])

    def test_scoped_repair_and_portal_alert_visibility(self):
        self.assertEqual(self.rows("SELECT COUNT(*) AS count FROM trades WHERE client_id=11"), [{"count": 0}])
        self.assertEqual(self.admin.get("/clients/1/repair-sbc").status_code, 405)
        self.assertEqual(self.post(self.admin, "/clients/1/repair-sbc").status_code, 302)
        self.assertEqual(self.rows("SELECT COUNT(*) AS count FROM trades"), [{"count": 0}])
        self.assertEqual(self.post(self.admin, "/alerts/new", {
            "action": "BUY", "stock": "EXAMPLE", "client_id": "2"}).status_code, 302)
        aid = self.rows("SELECT id FROM client_alerts")[0]["id"]
        self.assertEqual(self.post(self.client, f"/api/alerts/{aid}/acknowledge").status_code, 404)
        self.assertEqual(self.rows("SELECT id FROM client_alert_views"), [])

    def test_aggregate_matches_statement_and_routes_render(self):
        for _ in range(2):
            self.trade(buy_price="1", sell_price="1.05", sell_date="2025-01-02")
        self.trade(stock="UNPAIRED", buy_price="", sell_price="3", sell_date="2025-01-03")
        with self.app.app_context():
            summary = summarize(query_trades({"client_id": 1}))
            actual = next(row for row in aggregate_clients_sql() if row["id"] == 1)
        self.assertEqual(summary["commission"], Decimal("0.02"))
        self.assertEqual(actual["commission"], summary["commission"])
        self.assertEqual(actual["open"], summary["open"])
        for path in ("/", "/clients", "/clients/1", "/payments", "/trades", "/holdings", "/charts", "/alerts", "/todays-trade"):
            with self.subTest(path=path):
                self.assertEqual(self.admin.get(path).status_code, 200)

    def test_legacy_sqlite_upgrade_preserves_manual_funds(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("PRAGMA foreign_keys=ON")
        init_local(db)
        db.execute("INSERT INTO clients(id,name) VALUES (1,'Legacy')")
        db.execute("INSERT INTO trades(id,client_id,stock,quantity,buy_price,sell_price) VALUES (8,1,'TEST',1,5,6)")
        db.execute("DROP INDEX idx_funds_trade")
        db.execute("ALTER TABLE funds DROP COLUMN trade_id")
        for note in ("manual [Trade #8]", "[Realized Profit] TEST (1 sh) [Trade #8]"):
            db.execute("INSERT INTO funds(client_id,amount,added_on,notes) VALUES (1,1,'2025-01-01',?)", (note,))
        db.commit()
        init_local(db)
        self.assertEqual(db.execute("SELECT trade_id FROM funds ORDER BY id").fetchall(), [(None,), (8,)])
        init_local(db)
        db.execute("DELETE FROM trades WHERE id=8")
        self.assertEqual(db.execute("SELECT notes FROM funds").fetchall(), [("manual [Trade #8]",)])

    def test_edit_one_purchase_lot_keeps_the_other_lot_and_funding_flag(self):
        first = self.trade(quantity="2", buy_price="11", deduct_from_funds="1")
        second = self.trade(quantity="1", buy_price="15")
        share = self.rows("SELECT id FROM client_shares")[0]["id"]
        form = {"stock": "EXAMPLE", "quantity": "3", "buy_price": "12"}
        self.assertEqual(self.post(self.admin, f"/clients/1/shares/{share}/edit", form).status_code, 400)
        page = self.admin.get("/clients/1")
        self.assertIn(f'/trades/{second}/edit', page.text)
        edited = self.post(self.admin, f"/trades/{second}/edit", {
            "client_name": "First account", "stock": "EXAMPLE", "quantity": "1.5",
            "buy_price": "16", "buy_date": "2025-01-02",
        })
        self.assertEqual(edited.status_code, 302)
        lots = self.rows("SELECT id,quantity,buy_price,deduct_from_funds FROM trades ORDER BY id")
        self.assertEqual(lots, [
            {"id": first, "quantity": 2, "buy_price": 11, "deduct_from_funds": 1},
            {"id": second, "quantity": 1.5, "buy_price": 16, "deduct_from_funds": 0},
        ])

    def test_alias_is_used_after_save_and_targets_follow_rename(self):
        self.trade(stock="EXAMPLE OLD")
        self.post(self.admin, "/charts/targets/set", {"stock": "EXAMPLE OLD", "target_price": "30"})
        self.post(self.admin, "/admin/stocks/alias", {"canonical_name": "EXAMPLE", "aliases": "EXAMPLE OLD"})
        self.trade(stock="EXAMPLE OLD", quantity="2")
        self.assertEqual(self.rows("SELECT DISTINCT stock FROM trades"), [{"stock": "EXAMPLE"}])
        self.assertEqual(self.rows("SELECT stock,quantity FROM client_shares"), [{"stock": "EXAMPLE", "quantity": 3}])
        self.assertEqual(self.rows("SELECT stock FROM stock_price_targets"), [{"stock": "EXAMPLE"}])
        tid = self.rows("SELECT id FROM stock_price_targets")[0]["id"]
        self.assertEqual(self.post(self.admin, f"/charts/targets/{tid}/update", {"delta": "-5"}).status_code, 302)
        self.assertEqual(self.rows("SELECT target_price FROM stock_price_targets"), [{"target_price": 25}])
        self.assertEqual(self.post(self.admin, f"/charts/targets/{tid}/delete").status_code, 302)
        self.assertEqual(self.rows("SELECT id FROM stock_price_targets"), [])

    def test_client_trade_edit_logs_audit_history_and_blocks_cross_client_or_commission_edits(self):
        tid = self.trade(stock="EXAMPLE", quantity="100", buy_price="50", buy_date="2025-01-01")
        other_client = self.login("Second account")

        # Cross-client history read and edit are blocked
        self.assertEqual(other_client.get(f"/portal/trades/{tid}/history").status_code, 404)
        self.post(other_client, f"/portal/trades/{tid}/edit", {
            "stock": "EXAMPLE", "quantity": "1", "buy_price": "1", "buy_date": "2025-01-01",
        })
        self.assertEqual(self.rows("SELECT quantity, buy_price FROM trades WHERE id=?", (tid,)),
                         [{"quantity": 100, "buy_price": 50}])
        self.assertEqual(self.rows("SELECT id FROM trade_edit_history WHERE trade_id=?", (tid,)), [])

        # Commission override injection via client edit is rejected
        resp = self.post(self.client, f"/portal/trades/{tid}/edit", {
            "stock": "EXAMPLE", "quantity": "100", "buy_price": "50",
            "buy_date": "2025-01-01", "commission_override": "0",
        })
        self.assertEqual(resp.status_code, 400)

        # Client edits buy_price, quantity, and adds sell_price with a reason
        resp = self.post(self.client, f"/portal/trades/{tid}/edit", {
            "stock": "EXAMPLE", "quantity": "80", "buy_price": "55", "buy_date": "2025-01-01",
            "sell_price": "70", "sell_date": "2025-01-10", "notes": "Fixed from contract note",
            "edit_reason": "Broker note had 80 shares @ 55",
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(self.rows("SELECT quantity, buy_price, sell_price FROM trades WHERE id=?", (tid,)),
                         [{"quantity": 80, "buy_price": 55, "sell_price": 70}])
        self.assertEqual(self.rows("SELECT quantity FROM client_shares"), [])
        self.assertEqual(self.rows("SELECT amount FROM funds WHERE trade_id=?", (tid,)), [{"amount": 1200}])

        history = self.rows(
            "SELECT edited_by_role, edited_by_label, field_name, old_value, new_value, reason "
            "FROM trade_edit_history WHERE trade_id=? ORDER BY id ASC",
            (tid,),
        )
        by_field = {h["field_name"]: h for h in history}
        self.assertEqual(set(by_field), {"quantity", "buy_price", "sell_price", "sell_date", "notes"})
        self.assertEqual(by_field["buy_price"]["old_value"], "50")
        self.assertEqual(by_field["buy_price"]["new_value"], "55")
        self.assertEqual(by_field["buy_price"]["edited_by_role"], "client")
        self.assertEqual(by_field["buy_price"]["edited_by_label"], "First account")
        self.assertEqual(by_field["buy_price"]["reason"], "Broker note had 80 shares @ 55")

        # Client history JSON + portal badge render
        hist_json = self.client.get(f"/portal/trades/{tid}/history").get_json()
        self.assertEqual(len(hist_json["history"]), 5)
        portal_html = self.client.get("/portal").text
        self.assertIn("Edited (5)", portal_html)
        self.assertIn(f"/portal/trades/{tid}/edit", portal_html)

        # Admin follow-up edit also logs as admin
        self.assertEqual(self.post(self.admin, f"/trades/{tid}/edit", {
            "client_name": "First account", "stock": "EXAMPLE", "quantity": "80",
            "buy_price": "55", "buy_date": "2025-01-01", "sell_price": "72", "sell_date": "2025-01-10",
            "notes": "Fixed from contract note", "edit_reason": "Verified exit price",
        }).status_code, 302)
        admin_hist = self.admin.get(f"/trades/{tid}/history").get_json()["history"]
        self.assertEqual(admin_hist[0]["edited_by_role"], "admin")
        self.assertEqual(admin_hist[0]["field_name"], "sell_price")
        self.assertEqual(admin_hist[0]["old_value"], "70")
        self.assertEqual(admin_hist[0]["new_value"], "72")
        self.assertIn("Verified exit price", self.admin.get(f"/trades/{tid}/edit").text)

    def test_portal_partial_sell_with_buy_price_deducts_holdings_via_fifo(self):
        # Client holds 1500 shares across RELIANCE INDUSTRIES LTD and sells 750 with a buy price hint
        self.trade(stock="RELIANCE INDUSTRIES LTD", quantity="1500", buy_price="100", buy_date="2025-01-01")
        resp = self.post(self.client, "/portal/trades/new", {
            "stock": "RELIANCE",
            "quantity": "750",
            "buy_price": "105",
            "sell_price": "120",
            "buy_date": "2025-01-01",
            "sell_date": "2025-01-05",
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(self.rows("SELECT quantity FROM client_shares"), [{"quantity": 750}])
        closed = self.rows("SELECT quantity, buy_price, sell_price FROM trades WHERE sell_price IS NOT NULL")
        self.assertEqual(closed, [{"quantity": 750, "buy_price": 100, "sell_price": 120}])
