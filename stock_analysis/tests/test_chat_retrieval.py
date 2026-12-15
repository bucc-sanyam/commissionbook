import unittest

from stock_analysis.chat import Evidence, Research, answer


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.research = Research("bls", "v1", "BLS Polymers", "2026-12-08", (
            Evidence("E1", "cash", "Operating cash flow", "metric", metric="cash_flow",
                     value="₹35 crore", period="FY2026", basis="Standalone", refs=("source-2",)),
            Evidence("E2", "cash", "Operating cash flow", "metric", metric="cash_flow",
                     value="₹25 crore", period="FY2025", basis="Standalone", refs=("source-2",)),
        ))

    def test_typed_lookup_and_relative_follow_up(self):
        result = answer(self.research, "What was operating cash flow in FY2026?")
        self.assertEqual(result.kind, "answered")
        self.assertIn("₹35 crore", result.sections[0].text)
        self.assertEqual(result.sections[0].anchors, ("cash", "source-2"))
        follow_up = answer(self.research, "And the previous year?", topic=result.topic)
        self.assertIn("₹25 crore", follow_up.sections[0].text)
        self.assertEqual(answer(self.research, "Cash flow for FY2010?").kind, "insufficient_evidence")

    def test_watch_and_published_scenario_questions(self):
        rich = Research("gold", "v1", "MCX Gold", "2026-12-08", (
            Evidence("E1", "verdict", "What the research tracks and watches", "watch", "Watch central bank buying and US real yields."),
            Evidence("E2", "verdict", "Scenarios", "scenario", "Real yields fall case: ETF inflows accelerate."),
            Evidence("E3", "demand", "Who is buying gold right now?", "passage", "Central banks and ETFs led Q3 demand."),
        ))
        self.assertEqual(answer(rich, "What factors does the research track?").kind, "answered")
        self.assertEqual(answer(rich, "What is the bull case?").kind, "answered")
        self.assertEqual(answer(rich, "Who is buying gold right now?").kind, "answered")

    def test_ipo_subscription_table_retrieval(self):
        ipo = Research("acme-ipo", "v1", "Acme Solar", "2026-05-10", (
            Evidence("E1", "subscription", "QIB", "metric", "QIB IPO subscription: 48 subscribers", ("source-1",),
                     metric="ipo_subscription", value="48|12.40x|—|—", period="2026-05-10",
                     basis="Exchange status · As of 2026-05-10"),
            Evidence("E2", "subscription", "Retail (RII)", "metric", "Retail IPO subscription: 148,500 subscribers", ("source-1",),
                     metric="ipo_subscription", value="148,500|3.80x|—|—", period="2026-05-10",
                     basis="Exchange status · As of 2026-05-10"),
        ), asset_type="ipo")
        res = answer(ipo, "Make a table of how many people subscribed by category")
        self.assertEqual(res.kind, "answered")
        table = res.sections[0].table
        self.assertEqual(table.headers, ("Category", "Subscribers", "Subscription"))
        self.assertEqual(table.rows, (("QIB", "48", "12.40x"), ("Retail (RII)", "148,500", "3.80x")))
        self.assertEqual(res.sections[0].anchors, ("subscription", "source-1"))

        empty_ipo = Research("draft-ipo", "v1", "Draft Co", "2026-05-10", (
            Evidence("E1", "verdict", "Does the IPO merit subscription?", "passage", "Watch valuation at the upper band."),
        ), asset_type="ipo")
        self.assertEqual(answer(empty_ipo, "How many people subscribed to this IPO?").kind, "insufficient_evidence")
        self.assertEqual(answer(empty_ipo, "Does the IPO merit subscription?").kind, "answered")

    def test_ipo_objects_lockin_ownership_anchor_and_reservation_tables(self):
        ipo = Research("acme-ipo", "v1", "Acme Solar", "2026-05-10", (
            Evidence("E1", "issue_structure", "Debt repayment", "metric", "Object: Debt repayment", ("source-1",),
                     metric="ipo_objects", value="Debt Repayment|₹720|75%", basis="RHP Objects"),
            Evidence("E2", "ownership_lockin", "Anchor (50%)", "metric", "Lock-in 30 days", ("source-1",),
                     metric="ipo_lockin", value="1.69 Cr|30 days|Unlocks Jun 2026", basis="SEBI ICDR"),
            Evidence("E3", "ownership_lockin", "Promoters", "metric", "Promoters WACA", ("source-1",),
                     metric="ipo_ownership", value="80%|₹0|70.2%|₹18.5", basis="Capital structure"),
            Evidence("E4", "issue_structure", "HDFC MF", "metric", "Anchor investor", ("source-1",),
                     metric="ipo_anchor", value="Mutual Fund|₹120|26.7%", basis="Anchor notice"),
            Evidence("E5", "issue_structure", "Retail (RII)", "metric", "Quota", ("source-1",),
                     metric="ipo_reservations", value="35%|1|37|₹14,800|₹200,000", basis="RHP Issue Structure"),
        ), asset_type="ipo")
        self.assertEqual(answer(ipo, "Show objects of the issue").sections[0].table.rows[0], ("Debt repayment", "Debt Repayment", "₹720", "75%"))
        self.assertEqual(answer(ipo, "When can anchor investors unlock?").sections[0].table.rows[0][2], "30 days")
        self.assertEqual(answer(ipo, "What is the promoter WACA?").sections[0].table.rows[0][4], "₹18.5")
        self.assertEqual(answer(ipo, "Show anchor book allocation").sections[0].table.rows[0][0], "HDFC MF")
        self.assertEqual(answer(ipo, "What are category quotas?").sections[0].table.rows[0][1], "35%")
