"""Tests for IPO (ipo-v1) schema validation, view model, glossary, and portal routes."""
import copy
import json
import os
import re
import tempfile
import unittest
from pathlib import Path

from portal.backend.admin_signals import _render_batch_prompt, build_signal_contexts
from portal.backend.story_importer import StoryImportError
from portal.backend.story_v2 import normalize_v2_story, parse_and_validate_v2
from portal.backend.story_view_model import build_imported_story_view_model
from portal.backend.web import create_app
from stock_analysis.learning.glossary import list_glossary_entries


def _make_ipo_v1(name: str = "ACME SOLAR HOLDINGS") -> dict:
    return {
        "schema_version": "ipo-v1",
        "asset": {
            "type": "ipo",
            "name": name,
            "board": "mainboard",
            "icdr_route": "Reg 6(1)",
            "venue": "NSE",
            "symbol": "ACMESOLAR",
            "instrument": "equity",
            "currency": "INR",
            "quote_unit": "₹ / share",
            "category": "Renewable IPP",
        },
        "research_as_of": "2026-05-10",
        "hook": "Mainboard renewable IPP offering combining fresh debt paydown with partial PE exit.",
        "financials_through": "9M FY2026 (ended Dec 2025)",
        "reporting_basis": "Restated consolidated (RHP)",
        "kpis": [
            {"label": "Offer price band", "value": "₹380–₹400", "context": "Upper band P/E 28.4x post-issue FY25", "refs": ["S1"]},
            {"label": "Total issue size", "value": "₹1,500 Cr", "context": "₹1,000 Cr fresh + ₹500 Cr OFS", "refs": ["S1"]},
        ],
        "sources": [
            {
                "id": "S1",
                "title": "Acme Solar Red Herring Prospectus",
                "publisher": "SEBI",
                "url": "https://www.sebi.gov.in/filings/acme-rhp.pdf",
                "date": "2026-05-06",
            },
            {
                "id": "S2",
                "title": "SEBI Observation Letter",
                "publisher": "SEBI",
                "url": "https://www.sebi.gov.in/observations/acme",
                "date": "2026-04-20",
            },
        ],
        "tracking": {
            "price_feed": None,
            "news_keywords": [name, "Acme Solar IPO", "renewable IPP"],
        },
        "chapters": [
            {
                "id": "business",
                "short": "Business",
                "question": "How does the company make money?",
                "answer": "Long-term 25-year sovereign solar PPAs provide contracted cash flows.",
                "refs": ["S1"],
                "blocks": [
                    {
                        "type": "flow",
                        "steps": [
                            {"label": "Bid", "text": "Win SECI/NTPC reverse-auction tariffs"},
                            {"label": "Build", "text": "Commission utility-scale solar plants"},
                            {"label": "Collect", "text": "Bill 25-year tariffs under sovereign PPAs"},
                        ],
                    }
                ],
            },
            {
                "id": "issue_structure",
                "short": "Issue terms",
                "question": "Who gets the IPO money?",
                "answer": "Two-thirds of the ₹1,500 Cr offer pays down project debt; one-third exits an early PE investor.",
                "refs": ["S1"],
                "key_number": {"value": "₹1,000 Cr", "label": "Fresh issue proceeds entering the company"},
                "terms": ["face_value"],
                "blocks": [
                    {"type": "paragraph", "text": "Debt repayment lowers annual interest cost by ~₹88 Cr."},
                ],
            },
            {
                "id": "growth",
                "short": "Growth",
                "question": "How fast has revenue grown?",
                "answer": "Sales compounded 31% annually as operational capacity scaled from 1.2 GW to 2.1 GW.",
                "refs": ["S1"],
                "terms": ["cagr", "order_book"],
                "blocks": [{"type": "paragraph", "text": "FY25 revenue rose 32% YoY with 1.4 GW pipeline."}],
            },
            {
                "id": "profit",
                "short": "Margins",
                "question": "What drives margins and EPS?",
                "answer": "Operating margins expanded with lower module prices and scale leverage.",
                "refs": ["S1"],
                "terms": ["operating_margin", "eps"],
                "blocks": [{"type": "paragraph", "text": "OPM improved from 72% to 81% across FY23-FY25."}],
            },
            {
                "id": "cash",
                "short": "Cash & Debt",
                "question": "Do profits turn into cash?",
                "answer": "OCF consistently exceeds PAT though discom receivable cycles remain key.",
                "refs": ["S1"],
                "terms": ["cash_flow", "receivable_days"],
                "blocks": [{"type": "paragraph", "text": "Debtor days improved from 95 to 68 days."}],
            },
            {
                "id": "ownership_lockin",
                "short": "Promoters & Lock-in",
                "question": "Who is selling and when do shares unlock?",
                "answer": "Promoters dilute from 80% to 68% with zero OFS; PE stake halves and unlocks at 6 months.",
                "refs": ["S1"],
                "blocks": [{"type": "paragraph", "text": "PE investor WACA is ₹112 vs ₹400 upper band."}],
            },
            {
                "id": "valuation",
                "short": "Valuation",
                "question": "How expensive is the IPO vs. peers?",
                "answer": "At ₹400 upper band, post-issue P/E of 28.4x sits below peer median of 34.0x.",
                "refs": ["S1"],
                "terms": ["pe", "pb"],
                "blocks": [{"type": "paragraph", "text": "Post-issue EV/EBITDA and P/E embed partial deleveraging."}],
            },
            {
                "id": "risks_rhp",
                "short": "RHP Risks",
                "question": "What do RHP risk factors flag?",
                "answer": "Concentration in two state discoms and pending land approvals for 350 MW.",
                "refs": ["S1", "S2"],
                "terms": ["volatility", "drawdown"],
                "blocks": [
                    {
                        "type": "bullets",
                        "items": [
                            "Top 2 off-takers represent 58% of contracted capacity.",
                            "Contingent liabilities equal 14% of pre-issue net worth.",
                        ],
                    }
                ],
            },
            {
                "id": "verdict",
                "short": "Verdict",
                "question": "Does the IPO merit subscription?",
                "answer": "Reasonably priced growth IPO once debt paydown narrows interest drag.",
                "refs": ["S1", "S2"],
                "key_number": {"value": "28.4x P/E", "label": "Upper band post-issue multiple"},
                "blocks": [
                    {
                        "type": "verdict",
                        "optimism": ["25-year tariff visibility", "Fresh proceeds cut leverage by 22%"],
                        "caution": ["High capex intensity", "PE investor 6-month unlock overhang"],
                        "scenarios": [
                            {"case": "bull", "name": "On-time 1 GW COD", "text": "Interest savings plus commissioning lifts FY27 PAT 38%."},
                            {"case": "base", "name": "Steady execution", "text": "Gradual commissioning tracks ~16% annual compounding."},
                            {"case": "bear", "name": "Grid delay", "text": "Transmission bottleneck defers 400 MW revenue by 3 quarters."},
                        ],
                        "watch": ["Quarterly receivable days", "6-month PE lock-in expiry"],
                    }
                ],
            },
            {
                "id": "takeaways",
                "short": "Takeaways",
                "question": "What matters most before applying?",
                "answer": "Focus on post-issue debt service and 6-month institutional lock-in supply.",
                "refs": ["S1"],
                "terms": ["pe", "cash_flow"],
                "blocks": [
                    {
                        "type": "bullets",
                        "items": [
                            "Fresh issue ₹1,000 Cr strengthens balance sheet; ₹500 Cr is secondary OFS.",
                            "Compare post-issue P/E 28.4x and ROCE 13.8% against listed utility peers.",
                            "Track 1-month and 6-month anchor/PE lock-in expiry dates post listing.",
                        ],
                    }
                ],
            },
        ],
        "datasets": {
            "issue_terms": {
                "basis": "Acme Solar RHP dated 2026-05-06",
                "refs": ["S1"],
                "offer_stage": "bidding",
                "pricing_method": "book_built",
                "price_band_low": 380,
                "price_band_high": 400,
                "fixed_offer_price": None,
                "final_offer_price": None,
                "face_value": 2,
                "lot_size": 37,
                "fresh_issue_cr": 1000,
                "ofs_cr": 500,
                "total_issue_cr": 1500,
                "pre_issue_shares_cr": 18.0,
                "post_issue_shares_cr": 20.5,
                "open_date": "2026-05-14",
                "close_date": "2026-05-16",
                "allotment_date": "2026-05-19",
                "listing_date": "2026-05-21",
            },
            "objects_of_issue": {
                "basis": "Net fresh proceeds breakdown from RHP Objects section",
                "refs": ["S1"],
                "rows": [
                    {"object": "Repayment / prepayment of subsidiary debt", "amount_cr": 720, "pct_of_net_fresh": 75.0, "category": "debt_repayment"},
                    {"object": "General corporate purposes", "amount_cr": 240, "pct_of_net_fresh": 25.0, "category": "gcp"},
                ],
            },
            "annuals": {
                "basis": "Restated consolidated financials FY2023-FY2025 in INR Cr",
                "refs": ["S1"],
                "rows": [
                    {"year": "FY2023", "sales": 920, "operating_profit": 662, "net_profit": 140, "operating_cash_flow": 480},
                    {"year": "FY2024", "sales": 1180, "operating_profit": 910, "net_profit": 215, "operating_cash_flow": 690},
                    {"year": "FY2025", "sales": 1560, "operating_profit": 1264, "net_profit": 288, "operating_cash_flow": 875},
                ],
            },
            "ownership_transition": {
                "basis": "RHP Capital Structure at upper band",
                "refs": ["S1"],
                "rows": [
                    {"holder_group": "Promoters & Group", "pre_issue_pct": 80.0, "ofs_cr": 0, "post_issue_pct": 70.2, "waca_per_share": 18.5},
                    {"holder_group": "Early PE Investor", "pre_issue_pct": 20.0, "ofs_cr": 500, "post_issue_pct": 11.5, "waca_per_share": 112.0},
                    {"holder_group": "Public & New IPO", "pre_issue_pct": 0.0, "ofs_cr": None, "post_issue_pct": 18.3, "waca_per_share": None},
                ],
            },
            "lockin_schedule": {
                "basis": "SEBI ICDR mandatory lock-in schedule post allotment",
                "refs": ["S1"],
                "rows": [
                    {"category": "Anchor (50%)", "shares_or_pct": "1.69 Cr shares", "lockin_period": "30 days", "unlock_note": "Unlocks ~18 Jun 2026"},
                    {"category": "Anchor (Remaining 50%)", "shares_or_pct": "1.69 Cr shares", "lockin_period": "90 days", "unlock_note": "Unlocks ~17 Aug 2026"},
                    {"category": "Promoter MPC (20% post-issue)", "shares_or_pct": "20.0%", "lockin_period": "18 months", "unlock_note": "Core promoter minimum contribution"},
                    {"category": "Pre-IPO Non-Promoter", "shares_or_pct": "11.5%", "lockin_period": "6 months", "unlock_note": "PE investor residual stake"},
                ],
            },
            "peers": {
                "basis": "Listed Indian renewable utility comparison at upper IPO band",
                "refs": ["S1"],
                "rows": [
                    {"role": "subject", "name": "Acme Solar Holdings", "symbol": None, "pe": 28.4, "pb": 3.4, "sales_growth_pct": 32.2, "op_margin_pct": 81.0, "roce_pct": 13.8},
                    {"role": "peer", "name": "NTPC Green", "symbol": "NTPCGREEN", "pe": 42.1, "pb": 4.2, "sales_growth_pct": 24.5, "op_margin_pct": 83.2, "roce_pct": 11.4},
                    {"role": "peer", "name": "Adani Green", "symbol": "ADANIGREEN", "pe": 34.0, "pb": 5.1, "sales_growth_pct": 29.0, "op_margin_pct": 79.5, "roce_pct": 12.6},
                ],
            },
            "subscription": {
                "basis": "BSE/NSE consolidated IPO subscription status at cutoff",
                "as_of": "2026-05-10",
                "refs": ["S1"],
                "rows": [
                    {"category": "QIB", "subscribers_count": 48, "subscription_times": 12.40, "shares_offered": 9000000, "shares_bid": 111600000},
                    {"category": "NII (HNI)", "subscribers_count": 4120, "subscription_times": 6.25, "shares_offered": 4500000, "shares_bid": 28125000},
                    {"category": "Retail (RII)", "subscribers_count": 148500, "subscription_times": 3.80, "shares_offered": 10500000, "shares_bid": 39900000},
                    {"category": "Total", "subscribers_count": 152668, "subscription_times": 7.48, "shares_offered": 24000000, "shares_bid": 179625000},
                ],
            },
        },
    }


def _validate(doc: dict) -> dict:
    return parse_and_validate_v2(doc["asset"]["name"], json.dumps(doc))


class TestIpoStory(unittest.TestCase):
    def test_mainboard_ipo_validates_normalises_and_builds_10_chapter_vm(self):
        doc = _make_ipo_v1()
        parsed = normalize_v2_story(_validate(doc), doc["asset"]["name"])
        self.assertEqual(parsed["schema_version"], "ipo-v1")
        self.assertEqual(parsed["asset_type"], "ipo")
        self.assertEqual(parsed["board"], "mainboard")
        self.assertEqual(parsed["icdr_route"], "Reg 6(1)")
        self.assertEqual(parsed["chapter_count"], 10)

        vm = build_imported_story_view_model(parsed, parsed["asset_id"])
        self.assertEqual(len(vm["story"]["chapters"]), 10)
        self.assertNotIn("outlook", [c["id"] for c in vm["story"]["chapters"]])
        self.assertEqual(vm["diagnostics"], [])
        self.assertEqual(vm["story"]["ipo"]["price_display"], "₹380–₹400")
        self.assertEqual(vm["story"]["ipo"]["issue_size_display"], "₹1,500 Cr")
        self.assertEqual(vm["story"]["ipo"]["window_display"], "14–16 May 2026")
        self.assertEqual(vm["story"]["ipo"]["min_lot_display"], "₹14,800")
        self.assertFalse(vm["story"]["ipo"]["is_pure_ofs"])
        self.assertIsNotNone(vm["story"]["objects"])
        self.assertIsNotNone(vm["story"]["ipo_ownership_chart"])
        self.assertEqual(vm["peer_valuation"]["company"]["roce_pct"], 13.8)
        self.assertEqual(len(vm["story"]["ipo_subscription"]["rows"]), 4)
        self.assertEqual(vm["story"]["ipo_subscription"]["rows"][2]["subscribers_display"], "148,500")
        self.assertEqual(vm["story"]["ipo_subscription"]["rows"][3]["times_display"], "7.48x")

    def test_sme_fixed_price_and_draft_pure_ofs_variants(self):
        # 1) SME fixed price
        sme = _make_ipo_v1("KRONOX SME LABS")
        sme["asset"]["board"] = "sme"
        sme["asset"]["venue"] = "BSE"
        sme["datasets"]["issue_terms"].update({
            "offer_stage": "pre_open",
            "pricing_method": "fixed_price",
            "price_band_low": None,
            "price_band_high": None,
            "fixed_offer_price": 120,
            "lot_size": 1000,
        })
        parsed_sme = normalize_v2_story(_validate(sme))
        vm_sme = build_imported_story_view_model(parsed_sme, parsed_sme["asset_id"])
        self.assertEqual(vm_sme["story"]["ipo"]["board_label"], "SME")
        self.assertEqual(vm_sme["story"]["ipo"]["price_display"], "₹120")
        self.assertEqual(vm_sme["story"]["ipo"]["min_lot_display"], "₹120,000")

        # 2) Draft pure OFS with null prices/dates and omitted objects_of_issue
        draft = _make_ipo_v1("OFS DRAFT INDIA")
        draft["asset"]["venue"] = None
        draft["asset"]["symbol"] = None
        draft["asset"]["board"] = None
        draft["asset"]["icdr_route"] = None
        draft["datasets"].pop("objects_of_issue")
        draft["datasets"].pop("subscription", None)
        draft["datasets"]["issue_terms"].update({
            "offer_stage": "draft",
            "pricing_method": None,
            "price_band_low": None,
            "price_band_high": None,
            "fixed_offer_price": None,
            "final_offer_price": None,
            "lot_size": None,
            "fresh_issue_cr": 0,
            "ofs_cr": 800,
            "total_issue_cr": 800,
            "open_date": None,
            "close_date": None,
            "allotment_date": None,
            "listing_date": None,
        })
        parsed_draft = normalize_v2_story(_validate(draft))
        vm_draft = build_imported_story_view_model(parsed_draft, parsed_draft["asset_id"])
        self.assertEqual(vm_draft["story"]["ipo"]["offer_stage_label"], "DRHP Filed")
        self.assertEqual(vm_draft["story"]["ipo"]["price_display"], "Price TBD")
        self.assertEqual(vm_draft["story"]["ipo"]["window_display"], "Dates TBD")
        self.assertTrue(vm_draft["story"]["ipo"]["is_pure_ofs"])
        self.assertIsNone(vm_draft["story"]["ipo_subscription"])

    def test_ipo_validation_rejects_bad_inputs(self):
        bad_schema = _make_ipo_v1()
        bad_schema["schema_version"] = 2
        with self.assertRaises(StoryImportError):
            _validate(bad_schema)

        missing_it = _make_ipo_v1()
        del missing_it["datasets"]["issue_terms"]
        with self.assertRaises(StoryImportError):
            _validate(missing_it)

        bad_stage = _make_ipo_v1()
        bad_stage["datasets"]["issue_terms"]["offer_stage"] = "rumored"
        with self.assertRaises(StoryImportError):
            _validate(bad_stage)

        bad_band = _make_ipo_v1()
        bad_band["datasets"]["issue_terms"]["price_band_low"] = 450
        with self.assertRaises(StoryImportError):
            _validate(bad_band)

        bad_dates = _make_ipo_v1()
        bad_dates["datasets"]["issue_terms"]["open_date"] = "2026-05-18"
        with self.assertRaises(StoryImportError):
            _validate(bad_dates)

        bad_obj_cat = _make_ipo_v1()
        bad_obj_cat["datasets"]["objects_of_issue"]["rows"][0]["category"] = "dividends"
        with self.assertRaises(StoryImportError):
            _validate(bad_obj_cat)

        bad_feed = _make_ipo_v1()
        bad_feed["tracking"]["price_feed"] = {
            "symbol": "WRONG.NS",
            "label": "NSE: WRONG",
            "unit": "₹ / share",
            "is_proxy": False,
            "proxy_note": None,
        }
        with self.assertRaises(StoryImportError):
            _validate(bad_feed)

        bad_verdict = _make_ipo_v1()
        bad_verdict["chapters"][8]["blocks"][0]["optimism"] = [123]
        with self.assertRaises(StoryImportError):
            _validate(bad_verdict)

        bad_sub_cnt = _make_ipo_v1()
        bad_sub_cnt["datasets"]["subscription"]["rows"][0]["subscribers_count"] = -5
        with self.assertRaises(StoryImportError):
            _validate(bad_sub_cnt)

        bad_sub_float = _make_ipo_v1()
        bad_sub_float["datasets"]["subscription"]["rows"][0]["subscribers_count"] = 12.5
        with self.assertRaises(StoryImportError):
            _validate(bad_sub_float)

        bad_sub_date = _make_ipo_v1()
        bad_sub_date["datasets"]["subscription"]["as_of"] = "2026-05-11"
        with self.assertRaises(StoryImportError):
            _validate(bad_sub_date)

    def test_verdict_coerces_null_string_and_object_bullets(self):
        doc = _make_ipo_v1()
        vblk = doc["chapters"][8]["blocks"][0]
        vblk["optimism"] = [{"text": "Structured bullet with refs", "refs": ["S1"]}, " "]
        vblk["caution"] = "Single caution summary"
        vblk["watch"] = None
        parsed = normalize_v2_story(_validate(doc), doc["asset"]["name"])
        vm = build_imported_story_view_model(parsed, parsed["asset_id"])
        self.assertEqual(vm["story"]["optimism"], ["Structured bullet with refs"])
        self.assertEqual(vm["story"]["caution"], ["Single caution summary"])
        self.assertEqual(vm["story"]["watch"], [])

    def test_listed_ipo_accepts_matching_price_feed(self):
        doc = _make_ipo_v1()
        doc["datasets"]["issue_terms"]["offer_stage"] = "listed"
        doc["datasets"]["issue_terms"]["final_offer_price"] = 400
        doc["tracking"]["price_feed"] = {
            "symbol": "ACMESOLAR.NS",
            "label": "NSE: ACMESOLAR",
            "unit": "₹ / share",
            "is_proxy": False,
            "proxy_note": None,
        }
        parsed = _validate(doc)
        self.assertEqual(parsed["tracking"]["price_feed"]["symbol"], "ACMESOLAR.NS")

    def test_glossary_includes_ipo_terms(self):
        ipo_ids = {e.term_id for e in list_glossary_entries("ipo")}
        expected = {
            "anchor_lockin", "asba_allotment", "cagr", "cash_flow", "drawdown",
            "eps", "ev_ebitda", "face_value", "free_float_mps", "ofs",
            "operating_margin", "order_book", "pb", "pe", "receivable_days",
            "roce", "volatility", "waca",
        }
        self.assertEqual(ipo_ids, expected)

    def test_ipo_enriched_anchor_reservations_waca_ev_ebitda_and_visible_tables(self):
        from portal.backend.admin_signals import _render_batch_prompt, build_signal_contexts
        from portal.backend import analysis_repository as repo
        from portal.backend.database import get_db
        from portal.backend.story_view_model import build_summary_payload

        doc = _make_ipo_v1("RICHER IPO SOLAR")
        doc["datasets"]["issue_terms"].update({
            "qib_pct": 50,
            "nii_pct": 15,
            "retail_pct": 35,
            "retail_discount_rs": 10,
            "employee_discount_rs": 15,
            "registrar": "KFin Technologies",
        })
        doc["datasets"]["peers"]["rows"][0].update({"ev_ebitda": 18.2, "debt_to_equity": 0.9})
        doc["datasets"]["peers"]["rows"][1].update({"ev_ebitda": 24.5, "debt_to_equity": 1.4})
        doc["datasets"]["peers"]["rows"][2].update({"ev_ebitda": 20.1, "debt_to_equity": 1.1})
        doc["datasets"]["anchor_book"] = {
            "basis": "Anchor allotment notice dated 2026-05-10",
            "as_of": "2026-05-10",
            "refs": ["S1"],
            "qib_anchor_pct": 60.0,
            "anchor_amount_cr": 450.0,
            "anchor_price": 400,
            "top5_share_pct": 52.0,
            "domestic_mf_pct": 64.0,
            "rows": [
                {"investor": "HDFC Mutual Fund", "category": "Mutual Fund", "allocation_cr": 120.0, "pct_of_anchor": 26.7},
                {"investor": "Norges Bank", "category": "FPI / SWF", "allocation_cr": 90.0, "pct_of_anchor": 20.0},
            ],
        }
        doc["datasets"]["reservations"] = {
            "basis": "RHP Issue Structure quota and application matrix",
            "refs": ["S1"],
            "rows": [
                {"category": "Retail (RII)", "quota_pct": 35, "min_lots": 1, "min_shares": 37, "min_amount_rs": 14800, "max_amount_rs": 200000, "note": "Cut-off permitted"},
                {"category": "sNII (₹2L–10L)", "quota_pct": 5, "min_lots": 14, "min_shares": 518, "min_amount_rs": 207200, "max_amount_rs": 1000000, "note": "Allotment by lottery"},
            ],
        }
        doc["chapters"][3]["blocks"].append({
            "type": "table",
            "caption": "9M FY2026 stub profitability bridge",
            "columns": ["Period", "Revenue (₹ Cr)", "EBITDA Margin %"],
            "rows": [["9M FY2026", 1240, 80.2]],
        })
        parsed = normalize_v2_story(_validate(doc), doc["asset"]["name"])
        summary = build_summary_payload(parsed)
        self.assertEqual(summary["ipo"]["market_cap_display"], "₹8,200 Cr")
        self.assertEqual(summary["ipo"]["retail_odds_display"], "~1 in 4")

        tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(tmpdir.cleanup)
        app = create_app({
            "TESTING": True, "BACKEND_MODE": "local",
            "DATABASE": str(Path(tmpdir.name) / "test.db"),
            "SECRET_KEY": "s" * 48, "ADMIN_PASSWORD": "sample-admin-test-password", "ADMIN_PASSWORD_HASH": "",
        })
        client = app.test_client()
        r_login = client.get("/login")
        csrf_login = re.search(r'name="csrf_token" value="([^"]+)"', r_login.get_data(as_text=True)).group(1)
        client.post("/login", data={"csrf_token": csrf_login, "login_type": "admin", "password": "sample-admin-test-password"})
        with app.app_context():
            repo.save_imported_story(
                asset_id=parsed["asset_id"], stock_name=parsed["stock_name"], normalized_name="richer ipo solar",
                listing=parsed["listing"], raw_markdown="{}", story_payload=parsed,
                summary_payload=summary, identity_key=parsed["identity_key"], asset_type="ipo",
            )
            get_db().commit()
            ctxs = build_signal_contexts([parsed["asset_id"]])
            prompt = _render_batch_prompt(ctxs, "2026-05-10")
            self.assertIn("IPO Subscription:", prompt)
            self.assertIn("IPO Anchor Book:", prompt)
            self.assertIn("IPO Objects of Issue:", prompt)
            self.assertIn("IPO Seller WACA / OFS:", prompt)
            self.assertIn("MCap=₹8,200 Cr", prompt)

        html = client.get(f"/analysis/{parsed['asset_id']}").get_data(as_text=True)
        for token in (
            "₹8,200 Cr", "KFin Technologies", "Anchor book allocation", "HDFC Mutual Fund",
            "Category quotas", "sNII", "<th>EV/EBITDA</th>", "18.2x",
            "Offer ÷ WACA", "21.6x", "9M FY2026 stub profitability bridge",
        ):
            self.assertIn(token, html)

        lib_html = client.get("/analysis").get_data(as_text=True)
        self.assertIn("7.48x", lib_html)

    def test_single_quantified_object_skips_chart_and_keeps_table(self):
        doc = _make_ipo_v1("OYO ORAREL TEST")
        doc["datasets"]["objects_of_issue"]["rows"] = [
            {"object": "Investment in wholly owned subsidiary Oravel Hotels Limited", "amount_cr": 2512.5, "pct_of_net_fresh": None, "category": "capex"},
            {"object": "General corporate purposes", "amount_cr": None, "pct_of_net_fresh": None, "category": "gcp"},
        ]
        parsed = normalize_v2_story(_validate(doc), doc["asset"]["name"])
        vm = build_imported_story_view_model(parsed, parsed["asset_id"])
        self.assertIsNone(vm["story"]["objects"])
        self.assertEqual(len(vm["story"]["ipo_issue"]["objects"]["rows"]), 2)

    def test_portal_preview_publish_library_edit_and_signal_context(self):
        tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(tmpdir.cleanup)
        os.environ["ANALYSIS_STATE_PATH"] = str(Path(tmpdir.name) / "analysis_state.json")
        self.addCleanup(lambda: os.environ.pop("ANALYSIS_STATE_PATH", None))

        app = create_app({
            "TESTING": True,
            "BACKEND_MODE": "local",
            "DATABASE": str(Path(tmpdir.name) / "test.db"),
            "SECRET_KEY": "s" * 48,
            "ADMIN_PASSWORD": "sample-admin-test-password",
            "ADMIN_PASSWORD_HASH": "",
        })
        client = app.test_client()

        r_login = client.get("/login")
        csrf_login = re.search(r'name="csrf_token" value="([^"]+)"', r_login.get_data(as_text=True)).group(1)
        client.post("/login", data={"csrf_token": csrf_login, "login_type": "admin", "password": "sample-admin-test-password"})
        csrf = re.search(r'name="csrf_token" value="([^"]+)"', client.get("/analysis/import").get_data(as_text=True)).group(1)

        doc = _make_ipo_v1()
        prev = client.post("/analysis/import", data={
            "csrf_token": csrf,
            "stock_name": doc["asset"]["name"],
            "raw_markdown": json.dumps(doc),
            "action": "preview",
        })
        self.assertEqual(prev.status_code, 200)
        prev_html = prev.get_data(as_text=True)
        self.assertIn("Preview: ACME SOLAR HOLDINGS", prev_html)
        self.assertIn("Objects of the Fresh Issue", prev_html)

        pub = client.post("/analysis/import", data={
            "csrf_token": csrf,
            "stock_name": doc["asset"]["name"],
            "raw_markdown": json.dumps(doc),
            "action": "publish",
        }, follow_redirects=True)
        self.assertEqual(pub.status_code, 200)
        story_html = pub.get_data(as_text=True)
        self.assertIn("Open Now", story_html)
        self.assertIn("₹380–₹400", story_html)
        self.assertIn("₹1,500 Cr", story_html)
        self.assertIn("14–16 May 2026", story_html)
        self.assertIn('data-chart="objects"', story_html)
        self.assertIn('data-chart="ipo_ownership"', story_html)
        self.assertIn("Statutory lock-in &amp; share unlock calendar", story_html)
        self.assertIn("<th>ROCE</th>", story_html)
        self.assertIn("13.8%", story_html)
        self.assertRegex(story_html, r"analysis-story\.js\?v=\d+")
        self.assertIn("analysis-story.css?v=19", story_html)
        self.assertIn('id="subscription"', story_html)
        self.assertIn("Subscribers by investor category", story_html)
        self.assertIn("148,500", story_html)
        self.assertIn("152,668", story_html)
        self.assertIn("7.48x", story_html)
        self.assertLess(story_html.index('id="takeaways"'), story_html.index('id="subscription"'))
        self.assertLess(story_html.index('id="subscription"'), story_html.index('id="sources-title"'))

        lib = client.get("/analysis")
        self.assertEqual(lib.status_code, 200)
        lib_html = lib.get_data(as_text=True)
        self.assertIn('data-filter="ipo"', lib_html)
        self.assertIn(">IPOs</button>", lib_html)
        self.assertIn('data-asset-type="ipo"', lib_html)
        self.assertIn("Open Now", lib_html)

        # Edit IPO stage -> closed and verify updated summary persists
        edited = copy.deepcopy(doc)
        edited["datasets"]["issue_terms"]["offer_stage"] = "closed"
        edit_csrf = re.search(
            r'name="csrf_token" value="([^"]+)"',
            client.get(pub.request.path + "/edit").get_data(as_text=True),
        ).group(1)
        edited_res = client.post(
            pub.request.path + "/edit",
            data={
                "csrf_token": edit_csrf,
                "stock_name": edited["asset"]["name"],
                "raw_markdown": json.dumps(edited),
                "action": "publish",
            },
            follow_redirects=True,
        )
        self.assertEqual(edited_res.status_code, 200)
        self.assertIn("Closed", edited_res.get_data(as_text=True))

        # Admin signal context should include IPO offer terms cleanly
        with app.app_context():
            ctxs = build_signal_contexts()
            ipo_ctx = next(c for c in ctxs if c["asset_type"] == "ipo")
            prompt = _render_batch_prompt([ipo_ctx], "2026-05-10")
            self.assertIn("IPO Offer Terms:", prompt)
            self.assertIn("₹380–₹400", prompt)


if __name__ == "__main__":
    unittest.main()
