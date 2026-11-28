import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestOpenSet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = [tool.one_run(s, 0.05, n_cal=500, n_test=2000, n_unseen=500) for s in range(30)]

    def _mean(self, score, key):
        return np.mean([r[score][key] for r in self.runs])

    def test_known_type_rejection_at_most_alpha(self):
        for score in ("msp", "mahalanobis", "both"):
            m = self._mean(score, "known_cells_rejected")
            self.assertLessEqual(m, 0.05 + 0.006, score)          # conformal guarantee, sampling slack
            self.assertGreater(m, 0.05 - (0.02 if score == "both" else 0.01), score)

    def test_rejection_rate_tracks_alpha(self):
        for alpha in (0.01, 0.1, 0.2):
            m = np.mean([tool.one_run(s, alpha, n_cal=400, n_test=2000, n_unseen=10)["mahalanobis"]["known_cells_rejected"] for s in range(15)])
            self.assertAlmostEqual(m, alpha, delta=0.012 + 0.05 * alpha)

    def test_distance_catches_type_beyond_known_ones_but_msp_does_not(self):
        self.assertGreater(self._mean("mahalanobis", "rejected_beyond_a_type"), 0.95)
        self.assertLess(self._mean("msp", "rejected_beyond_a_type"), 0.1)
        self.assertLess(self._mean("msp", "auroc_beyond_a_type"), 0.5)       # MSP is more confident there

    def test_msp_catches_type_between_known_ones(self):
        self.assertGreater(self._mean("msp", "rejected_between_types"), 3 * self._mean("mahalanobis", "rejected_between_types"))

    def test_combined_rule_catches_both(self):
        self.assertGreater(self._mean("both", "rejected_beyond_a_type"), 0.9)
        self.assertGreater(self._mean("both", "rejected_between_types"), 2 * self._mean("mahalanobis", "rejected_between_types"))

    def test_auroc_matches_pairwise_count(self):
        rng = np.random.default_rng(0)
        a, b = rng.integers(0, 6, 40).astype(float), rng.integers(2, 9, 30).astype(float)   # many ties
        brute = np.mean([(y > x) + 0.5 * (y == x) for x in a for y in b])
        self.assertAlmostEqual(tool.auroc(a, b), brute, places=12)
        self.assertAlmostEqual(tool.auroc(np.zeros(5), np.ones(5)), 1.0)

    def test_mahalanobis_matches_direct_formula(self):
        rng = np.random.default_rng(1)
        X, y = tool.make_cells(rng, 300, tool.MU)
        m = tool.lda_fit(X, y, 4)
        d = X[5] - m["mu"][2]
        self.assertAlmostEqual(tool.mahalanobis_sq(X[5:6], m)[0, 2], d @ m["Si"] @ d, places=10)

    def test_threshold_rank_rule(self):
        s = np.arange(1, 20.0)                                   # n = 19
        self.assertEqual(tool.rejection_threshold(s, 0.1), 18.0)
        self.assertEqual(tool.rejection_threshold(s, 0.01), float("inf"))


if __name__ == "__main__":
    unittest.main()
