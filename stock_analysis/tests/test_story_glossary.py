import unittest

from stock_analysis.learning.glossary import GLOSSARY_ENTRIES, evaluate_calculator

NEW_TERMS = (
    "operating_margin", "cagr", "moving_average", "volatility", "drawdown", "receivable_days", "real_yield",
    "ofs", "waca", "anchor_lockin", "asba_allotment", "ev_ebitda", "roce", "free_float_mps",
)


class StoryGlossaryTests(unittest.TestCase):
    def test_new_terms_are_complete(self):
        for term_id in NEW_TERMS:
            with self.subTest(term=term_id):
                entry = GLOSSARY_ENTRIES[term_id]
                self.assertEqual(entry.term_id, term_id)
                self.assertTrue(entry.short_definition and entry.why_it_matters and entry.limitation)
                self.assertLess(entry.check_answer_index, len(entry.check_options))
                self.assertTrue(entry.source_url.startswith("https://"))

    def test_all_glossary_entries_have_specific_source_urls(self):
        for term_id, entry in GLOSSARY_ENTRIES.items():
            with self.subTest(term=term_id):
                self.assertNotEqual(entry.source_url.rstrip("/"), "https://zerodha.com/varsity")
                self.assertNotIn("the-p-e-ratio", entry.source_url)
                self.assertTrue(entry.source_url.startswith("https://"))

    def test_new_calculators(self):
        margin = evaluate_calculator("operating_margin", {"operating_profit": 42, "sales": 349})
        self.assertTrue(margin["ok"])
        self.assertEqual(margin["result"], 12.03)
        growth = evaluate_calculator("cagr", {"start": 100, "end": 121, "years": 2})
        self.assertEqual(growth["result"], 10.0)
        self.assertFalse(evaluate_calculator("cagr", {"start": 0, "end": 121, "years": 2})["ok"])
        self.assertFalse(evaluate_calculator("operating_margin", {"operating_profit": 1, "sales": 0})["ok"])
        self.assertEqual(evaluate_calculator("ev_ebitda", {"ev_cr": 1200, "ebitda_cr": 150})["result"], 8.0)
        self.assertEqual(evaluate_calculator("roce", {"ebit_cr": 30, "capital_employed_cr": 200})["result"], 15.0)


if __name__ == "__main__":
    unittest.main()
