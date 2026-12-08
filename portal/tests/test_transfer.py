import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from portal.backend.database import init_local
from portal.backend.transfer import inspect_local
from portal.backend.validation import ValidationError


class TransferTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.path = self.root / "source.sqlite"
        self.db = sqlite3.connect(self.path)
        self.addCleanup(self.db.close)
        init_local(self.db)
        self.db.execute("""INSERT INTO clients(id,name,portfolio_amount,password_hash,username,password_changed)
                           VALUES (1,'Sample account',100,'test-hash','sample-account',1)""")
        self.db.execute("""INSERT INTO trades(id,client_id,stock,quantity,buy_price,buy_date,deduct_from_funds)
                           VALUES (5,1,'EXAMPLE',1.5,10,'2026-05-04',1)""")
        self.db.execute("INSERT INTO funds(client_id,amount,trade_id,added_on) VALUES (1,-2,5,'2026-05-04')")
        self.db.execute("INSERT INTO client_shares(client_id,stock,quantity,buy_price) VALUES (1,'EXAMPLE',1.5,10)")
        self.db.execute("INSERT INTO stock_price_targets(stock,target_price) VALUES ('EXAMPLE',12)")
        self.db.execute("INSERT INTO payment_reports(id,client_id,amount) VALUES ('report',1,5)")
        self.db.execute("""INSERT INTO uploads(client_name,filename,submitted_phone,review_rows,review_status)
                           VALUES ('Guest','evidence.png','5550100000',?,'pending')""",
                        (json.dumps([{"stock": "EXAMPLE", "quantity": "1", "buy_price": "4", "buy_date": "2026-06-01"}]),))
        self.db.execute("INSERT INTO settings(key,value) VALUES ('dismissed_holding_mismatches','[]')")
        self.db.execute("INSERT INTO auth_sessions(token_hash,expires_at) VALUES ('source-session',1)")
        self.db.execute("INSERT INTO settings(key,value) VALUES ('admin_password','source-admin-credential')")
        self.db.commit()
        Image.new("RGB", (2, 2)).save(self.root / "evidence.png")

    def test_snapshot_preserves_ledger_state_and_excludes_login_capabilities(self):
        snapshot = inspect_local(self.path, self.root)
        self.assertEqual(snapshot["clients"][0]["password_hash"], "test-hash")
        self.assertEqual(snapshot["clients"][0]["portfolio_amount"], 100)
        self.assertEqual(snapshot["trades"][0]["deduct_from_funds"], 1)
        self.assertEqual(snapshot["funds"][0]["trade_id"], 5)
        self.assertEqual(snapshot["client_shares"][0]["quantity"], 1.5)
        self.assertEqual(snapshot["stock_price_targets"][0]["target_price"], 12)
        self.assertEqual(snapshot["payment_reports"][0]["amount"], 5)
        self.assertEqual(snapshot["uploads"][0]["review_status"], "pending")
        self.assertEqual(snapshot["uploads"][0]["filename"], snapshot["assets"][0]["path"])
        self.assertIn("dismissed_holding_mismatches", snapshot["settings"])
        self.assertNotIn("auth_sessions", snapshot)
        self.assertNotIn("admin_password", snapshot["settings"])
        self.assertEqual(self.db.execute("SELECT filename FROM uploads").fetchone()[0], "evidence.png")

    def test_invalid_legacy_dates_require_correction_without_substituting_today(self):
        self.db.execute("UPDATE trades SET buy_date=NULL WHERE id=5")
        self.db.commit()
        with self.assertRaisesRegex(ValidationError, "buy price and date"):
            inspect_local(self.path, self.root)
        self.assertIsNone(self.db.execute("SELECT buy_date FROM trades WHERE id=5").fetchone()[0])

    def test_missing_attached_evidence_fails_preflight(self):
        self.db.execute("""INSERT INTO upload_assets(path,owner_hash,scope_hash,content_type,byte_size,expires_at,upload_id)
                           VALUES ('unlisted.png','owner','scope','image/png',20,1,1)""")
        self.db.commit()
        with self.assertRaisesRegex(ValidationError, "attached evidence"):
            inspect_local(self.path, self.root)


if __name__ == "__main__":
    unittest.main()
