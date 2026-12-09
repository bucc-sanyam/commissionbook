"""End-to-end tests for 'Add analysis' (Stock & Commodity v1 and legacy import) on disposable DB."""
import os
import re
import tempfile
import unittest
from pathlib import Path

from portal.backend.story_importer import StoryImportError, parse_stock_story_markdown
from portal.backend.web import create_app


SAMPLE_V1 = """```markdown
# Acme Polymers Limited
Story format: 1
Research date: 2026-12-09
Listing: NSE: ACMEPOLY
Industry: Specialty Polymers
Price as of: 2026-12-08
Financials through: Q2 FY27 (ended 2026-09-30) and FY26 (ended 2026-03-31)
Reporting basis: Consolidated

Acme Polymers manufactures specialty polymer compounds for automotive and electrical customers.

### Executive KPI Snapshot
| Metric | Value | Period and context |
| --- | --- | --- |
| Latest Close | ₹310 | 2026-12-08 EOD [S1] |

## ACT I — THE BUSINESS
### Chapter 1: How does the company make money?
Acme sells compounded resins B2B [S1].
Key figure: 310 | Closing price on 2026-12-08

## ACT II — THE NUMBERS
### Chapter 2: Where is sales growth coming from?
Steady volume growth.
#### Annual financials
| Year | Sales | Operating profit | Net profit | Operating cash flow |
| --- | --- | --- | --- | --- |
| FY2025 | 400 | 48 | 30 | 32 |
| FY2026 | 460 | 56 | 36 | 38 |
### Chapter 3: How much of that growth reaches profit?
Margins expanded.
### Chapter 4: Does profit turn into cash, and what does the company owe?
Low debt.
### Chapter 5: What are investors paying compared with peers?
Modest multiple.
### Chapter 6: Who owns the company, and what has changed?
Promoters hold 70%.
### Chapter 7: Has the share price kept pace with the business?
Aligned.

## ACT III — THE MARKET
### Chapter 8: What does the price history show?
Consolidating.
### Chapter 9: Which recent events matter to shareholders?
Capacity expansion.

## ACT IV — THE VERDICT
### Chapter 10: What could go right or wrong?
#### Reasons for optimism
- Strong demand.
#### Reasons for caution
- Feedstock swings.
#### Scenarios
- Base case steady.
#### What to watch
- Gross margin.
### Chapter 11: What should a shareholder take away?
Watch cash conversion.
### Chapter 12: What could move the shares in the near term?
Q3 results.

### Sources & Audit Trail
- S1 | [NSE Filing — Q2 FY27](https://www.nseindia.com/)
```"""


class TestStoryImport(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        os.environ["ANALYSIS_STATE_PATH"] = str(Path(self.tmpdir.name) / "analysis_state.json")
        self.app = create_app({
            "TESTING": True,
            "BACKEND_MODE": "local",
            "DATABASE": str(Path(self.tmpdir.name) / "test.db"),
            "SECRET_KEY": "s" * 48,
            "ADMIN_PASSWORD": "sample-admin-test-password",
            "ADMIN_PASSWORD_HASH": "",
        })
        self.client = self.app.test_client()

    def tearDown(self):
        os.environ.pop("ANALYSIS_STATE_PATH", None)
        self.tmpdir.cleanup()

    def _login_admin(self):
        r = self.client.get("/login")
        m = re.search(r'name="csrf_token" value="([^"]+)"', r.get_data(as_text=True))
        self.client.post("/login", data={"csrf_token": m.group(1), "login_type": "admin", "password": "sample-admin-test-password"})
        r2 = self.client.get("/analysis/import")
        m2 = re.search(r'name="csrf_token" value="([^"]+)"', r2.get_data(as_text=True))
        return m2.group(1)

    def test_v1_preview_publish_edit_and_xss_sanitization(self):
        csrf = self._login_admin()
        unsafe = SAMPLE_V1.replace("Steady volume growth.", "<script>alert(1)</script> [bad](javascript:alert(1))")
        prev = self.client.post("/analysis/import", data={
            "csrf_token": csrf,
            "stock_name": "Acme Polymers",
            "raw_markdown": unsafe,
            "action": "preview",
        })
        self.assertEqual(prev.status_code, 200)
        html = prev.get_data(as_text=True)
        self.assertIn("Preview: Acme Polymers Limited", html)
        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertNotIn('href="javascript:alert(1)"', html)

        pub = self.client.post("/analysis/import", data={
            "csrf_token": csrf,
            "stock_name": "Acme Polymers",
            "raw_markdown": SAMPLE_V1,
            "action": "publish",
        }, follow_redirects=True)
        self.assertEqual(pub.status_code, 200)
        self.assertIn("Acme Polymers Limited", pub.get_data(as_text=True))

        # Library lists it
        lib = self.client.get("/analysis")
        self.assertIn("Acme Polymers Limited", lib.get_data(as_text=True))

        # Edit on same URL
        asset_id = parse_stock_story_markdown("Acme Polymers", SAMPLE_V1)["asset_id"]
        edit = self.client.post(f"/analysis/{asset_id}/edit", data={
            "csrf_token": csrf,
            "stock_name": "Acme Polymers",
            "raw_markdown": SAMPLE_V1.replace("Consolidating.", "Updated market note."),
            "action": "publish",
        }, follow_redirects=True)
        self.assertEqual(edit.status_code, 200)
        self.assertIn("Updated market note.", edit.get_data(as_text=True))

    def test_legacy_bharat_rasayan_import_if_present(self):
        path = Path("stock_analysis/bharat rasayan.md")
        if not path.exists():
            self.skipTest("bharat rasayan.md not present")
        raw = path.read_text(encoding="utf-8")
        parsed = parse_stock_story_markdown("Bharat Rasayan", raw)
        self.assertEqual(parsed["format"], "legacy")
        self.assertEqual(len(parsed["chapters"]), 12)
        self.assertGreater(len(parsed["sources"]), 5)

    def test_malformed_and_unsupported_version_errors(self):
        with self.assertRaises(StoryImportError):
            parse_stock_story_markdown("Acme", SAMPLE_V1.replace("Story format: 1", "Story format: 99"))
        with self.assertRaises(StoryImportError):
            parse_stock_story_markdown("Wrong Name", SAMPLE_V1)
        with self.assertRaises(StoryImportError):
            parse_stock_story_markdown("Acme Polymers", "# Acme Polymers\nStory format: 1\n## ACT I — THE BUSINESS\n### Chapter 1: Only one\n")


if __name__ == "__main__":
    unittest.main()


COMMODITY_V1 = """```markdown
# MCX SILVER
Story format: 1
Asset type: commodity
Research date: 2026-12-09
Listing: MCX: SILVER
Category: Precious metals
Instrument: futures
Contract: SILVER 05MAR2027
Currency: INR
Quote unit: per 1 kg
Price as of: 2026-12-08
Price basis: Settlement on MCX

Silver tracks industrial demand and precious-metal flows.

### Executive KPI Snapshot
| Metric | Value | Period and context |
| --- | --- | --- |
| Settlement | ₹91,200 | 2026-12-08 [S1] |

## ACT I — WHAT IT IS
### Chapter 1: What is the instrument and how is its price formed?
MCX Silver is a 30 kg futures contract quoted per 1 kg [S1].

## ACT II — THE NUMBERS
### Chapter 2: What do supply, demand and inventories show?
#### Supply and demand
| Period | Geography | Measure | Value | Unit |
| --- | --- | --- | --- | --- |
| 2026 | Global | Industrial demand | 680 | Moz |
### Chapter 3: Which forces are moving this market?
#### Market drivers
| Driver | Mechanism | Current reading | Directional effect |
| --- | --- | --- | --- |
| USD/INR | Import cost | 84.5 | Supportive |
### Chapter 4: How do the quote, contract and settlement work?
#### Contract specification
| Quote quantity | Lot quantity | Physical unit | Currency | Effective date |
| --- | --- | --- | --- | --- |
| 1 | 30 | kg | INR | 2026-12-08 |

## ACT III — THE MARKET
### Chapter 5: What does the price history show?
Steady uptrend.
### Chapter 6: Which events changed the picture?
Solar demand rose.

## ACT IV — THE VERDICT
### Chapter 7: What could go right or wrong?
#### Reasons for optimism
- Industrial demand.
#### Reasons for caution
- Rate hikes.
#### Scenarios
- Range-bound.
#### What to watch
- Dollar index.
### Chapter 8: What should the reader remember?
Quote unit vs lot size.
### Chapter 9: What could move the price next?
Fed decision.

### Sources & Audit Trail
- S1 | [MCX — Silver Contract](https://www.mcxindia.com/)
```"""


class TestCommodityImport(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        os.environ["ANALYSIS_STATE_PATH"] = str(Path(self.tmpdir.name) / "analysis_state.json")
        self.app = create_app({
            "TESTING": True,
            "BACKEND_MODE": "local",
            "DATABASE": str(Path(self.tmpdir.name) / "test.db"),
            "SECRET_KEY": "s" * 48,
            "ADMIN_PASSWORD": "sample-admin-test-password",
            "ADMIN_PASSWORD_HASH": "",
        })
        self.client = self.app.test_client()

    def tearDown(self):
        os.environ.pop("ANALYSIS_STATE_PATH", None)
        self.tmpdir.cleanup()

    def test_commodity_v1_contract_lot_and_hook_fix(self):
        parsed = parse_stock_story_markdown("MCX SILVER", COMMODITY_V1)
        self.assertEqual(parsed["asset_type"], "commodity")
        self.assertEqual(parsed["chapter_count"], 9)
        self.assertEqual(parsed["hook"], "Silver tracks industrial demand and precious-metal flows.")
        self.assertIsNotNone(parsed["contract_spec"])
        self.assertEqual(parsed["contract_spec"]["multiplier"], 30.0)

        r = self.client.get("/login")
        m = re.search(r'name="csrf_token" value="([^"]+)"', r.get_data(as_text=True))
        self.client.post("/login", data={"csrf_token": m.group(1), "login_type": "admin", "password": "sample-admin-test-password"})
        r2 = self.client.get("/analysis/import")
        csrf = re.search(r'name="csrf_token" value="([^"]+)"', r2.get_data(as_text=True)).group(1)

        pub = self.client.post("/analysis/import", data={
            "csrf_token": csrf,
            "stock_name": "MCX SILVER",
            "raw_markdown": COMMODITY_V1,
            "action": "publish",
        }, follow_redirects=True)
        self.assertEqual(pub.status_code, 200)
        html = pub.get_data(as_text=True)
        self.assertIn("Contract Lot Impact", html)
        self.assertIn("30.0× per lot", html)
