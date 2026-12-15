"""Index scope is checked on the title before model selection and on saved citations."""
import unittest

from stock_analysis.news.matching import index_eligible, is_stock_specific, market_items, match_assets
from stock_analysis.news.models import AssetContext, NewsItem


def item(identifier, title, summary="", source_id="et_markets", kind="publisher"):
    return NewsItem(identifier, f"https://example.org/{identifier}", title, summary, source_id,
                    "Example", kind, "2026-12-15T06:00:00+00:00", identifier)


class IndexScopeTests(unittest.TestCase):
    def test_one_issuer_does_not_qualify_even_when_a_benchmark_or_metal_is_named(self):
        for title in ("SBC Exports gains as Nifty slips", "Stock market today: TCS outperforms Nifty",
                      "Bank Nifty: HDFC Bank announces higher profit", "Shares of ICICI Bank fall 2%",
                      "Bank Nifty slips as HDFC Bank shares fall", "Nifty falls as ICICI Bank weighs",
                      "Nifty 50 stock rises despite weak markets", "Nifty constituent gets new order",
                      "RBI imposes penalty on one lender", "SEBI to investigate resignation of auditors at SpiceJet",
                      "MCX shares soar as bullion rebounds", "Gold loan company raises capital",
                      "Silver Touch Technologies beats street estimates", "Gold prices lift jeweller shares",
                      "Private bank IPO opens today", "Silver miner shares rise", "Bank Nifty stock to watch",
                      "HDFC Bank drags Bank Nifty lower", "Nifty slips as ICICI Bank falls 3%",
                      "Kotak Mahindra Bank shares fall 2%", "Buzzing stocks: L&T, Apollo Hospital",
                      "Negative Breakout: These 7 stocks closed below their 200-DMAs",
                      "Nifty falls as Reliance drops 3%"):
            with self.subTest(title=title):
                self.assertFalse(index_eligible(title))

    def test_market_scope_is_distinct_from_the_banking_index(self):
        for title in ("Nifty 50 closes up 2%", "Sensex gives up opening gains",
                      "Asia stocks rise as chipmakers rebound; AI concerns remain",
                      "Indian shares close higher", "FII inflows boost equities"):
            with self.subTest(title=title):
                self.assertTrue(index_eligible(title, "idx_nifty50"))
                self.assertFalse(index_eligible(title, "idx_banknifty"))
        for title in ("Nifty Bank ends lower", "Bank Nifty drops as private banks weigh",
                      "Nifty PSU Bank index falls 2%", "Banking sector credit growth slows"):
            with self.subTest(title=title):
                self.assertTrue(index_eligible(title, "idx_banknifty"))
                self.assertFalse(index_eligible(title, "idx_nifty50"))

    def test_no_index_predictions_or_company_fundraising(self):
        for title in ("Nifty prediction for tomorrow, December 15: 26,000 a stiff resistance; can bulls trigger a breakout?",
                      "Market may open positive on India-US deal but inflation may temper bulls"):
            self.assertFalse(index_eligible(title))
        for title in ("Antares Nuclear has raised $935M in less than 5 months", "Startup raises ₹700 crore",
                      "Chipmaker secures seed funding", "Oracle beats on earnings and guidance as cloud revenue jumps 80%",
                      "Chipmaker announces quarterly results", "Bank reports a net loss"):
            with self.subTest(title=title):
                self.assertTrue(is_stock_specific(title))
        self.assertFalse(is_stock_specific("Company launches a new processor for cloud software"))
        self.assertFalse(is_stock_specific("Government raises tariffs on vehicle imports"))

    def test_policy_and_bullion_can_inform_either_index(self):
        for title in ("RBI policy update", "US Fed holds rates", "India's CPI rises in November",
                      "MCX Gold and Silver prices tumble", "Silver futures rise on MCX",
                      "MCX silver hits a record", "Spot gold up 1%", "Nifty 50 and Bank Nifty end higher",
                      "Gold muted as rate-hike bets weigh", "Precious metals: MCX silver climbs 2%"):
            with self.subTest(title=title):
                self.assertTrue(index_eligible(title, "idx_banknifty"))
                self.assertTrue(index_eligible(title, "idx_nifty50"))
                self.assertTrue(index_eligible(title, None))
                self.assertFalse(index_eligible(title, "unknown"))

    def test_single_company_stays_available_to_asset_matching(self):
        stock = item("N1", "SBC Exports wins a contract", "The Nifty and Bank Nifty ended higher.")
        direct = item("N2", "Bank Nifty gains 1%", "Banking shares lead gains.")
        copy = item("N3", "Bank Nifty gains 1%", source_id="gn_in_biz")
        official = item("N4", "RBI fines a private lender", source_id="rbi", kind="official")
        self.assertEqual(market_items([stock, copy, official, direct], limit=1), [direct])
        self.assertEqual(market_items([stock, official], limit=10), [])
        asset = AssetContext("sbc", "SBC Exports", "equity", "", ("SBC Exports",), "")
        self.assertEqual(match_assets([stock], [asset], per_asset=3), {"sbc": ["N1"]})
        self.assertTrue(is_stock_specific("SBC Exports shares rose 5%."))
        self.assertTrue(is_stock_specific("HDFC Bank shares led the decline."))
        self.assertFalse(is_stock_specific("Banking shares led the index decline."))
        self.assertFalse(is_stock_specific("Technology and bank shares made gains."))
