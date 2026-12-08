"""Tests for mcx-bhavcopy and GDELT news CLI tools."""
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from stock_analysis.cli import main


class TestCliTools(unittest.TestCase):
    def test_mcx_bhavcopy_cli(self):
        csv_content = "TradDt,Src,TckrSymb,FinInstrmTp,XpryDt,ClsPric\n2026-12-08,MCX,GOLD,COF,2027-02-05,77290.0\n"
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write(csv_content)
            path = f.name
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = main(["mcx-bhavcopy", path])
            self.assertEqual(rc, 0)
            out = json.loads(buf.getvalue())
            self.assertTrue(len(out) >= 1)
        finally:
            Path(path).unlink(missing_ok=True)

    @patch("stock_analysis.providers.public_data.httpx.get")
    def test_gdelt_news_cli(self, mock_get):
        class FakeResp:
            def raise_for_status(self):
                pass
            def json(self):
                return {"articles": [{"title": "BLS Polymers update", "url": "https://example.com", "domain": "example.com"}]}

        mock_get.return_value = FakeResp()
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = main(["news", "--asset-id", "eq_bls_polymers", "--days", "30"])
        self.assertEqual(rc, 0)
        out = json.loads(buf.getvalue())
        self.assertTrue(len(out) >= 1)


if __name__ == "__main__":
    unittest.main()
