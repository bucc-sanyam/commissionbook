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
