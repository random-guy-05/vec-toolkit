import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestGlossary(unittest.TestCase):
    def test_every_property_holds_across_seeds(self):
        for s in range(6):
            r = tool.run(s)
            bad = [e["term"] for e in r["glossary"] if not e["property_holds"]]
            self.assertEqual(bad, [], f"seed {s}")

    def test_terms_unique_and_defined(self):
        terms = [t for t, *_ in tool.GLOSSARY]
        self.assertEqual(len(terms), len(set(terms)))
        for t, d, demo, chk in tool.GLOSSARY:
            self.assertGreater(len(d), 20)

    def test_cpm_closed_form(self):
        X = np.array([[1, 3], [0, 4]], float)
        cpm = 1e6 * X / X.sum(1, keepdims=True)
        np.testing.assert_allclose(cpm, [[2.5e5, 7.5e5], [0, 1e6]])

    def test_pseudobulk_and_split_half(self):
        for s in range(4):
            rng = np.random.default_rng(s)
            self.assertTrue(tool.demo_pseudobulk(rng)["total_preserved"])
            r = tool.demo_split_half(np.random.default_rng(s))
            self.assertGreater(r["half_vs_half"], 0)

    def test_deterministic(self):
        self.assertEqual(tool.run(3), tool.run(3))


if __name__ == "__main__":
    unittest.main()
