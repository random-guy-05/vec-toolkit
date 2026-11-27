import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestKendall(unittest.TestCase):
    def test_closed_form_with_ties(self):
        self.assertEqual(tool.counts([1, 2, 2, 3], [1, 2, 3, 3]), (4, 0, 1, 1))
        self.assertAlmostEqual(tool.tau_b([1, 2, 2, 3], [1, 2, 3, 3]), 0.8)
        self.assertAlmostEqual(tool.tau_a([1, 2, 2, 3], [1, 2, 3, 3]), 4 / 6)

    def test_identity_and_reversal(self):
        x = np.random.default_rng(0).normal(size=15)
        self.assertEqual(tool.tau_b(x, x), 1.0)
        self.assertEqual(tool.tau_b(x, -x), -1.0)

    def test_monotone_invariance(self):
        for seed in (1, 2, 3):
            r = np.random.default_rng(seed)
            x, y = r.normal(size=20), r.normal(size=20)
            self.assertAlmostEqual(tool.tau_b(x, y), tool.tau_b(np.exp(x), 5 * y + 2))

    def test_null_centered_and_p_uniformish(self):
        r = np.random.default_rng(4)
        taus = [tool.tau_b(r.normal(size=20), r.normal(size=20)) for _ in range(400)]
        self.assertLess(abs(np.mean(taus)), 0.03)
        ps = [tool.permutation_p(r.normal(size=12), r.normal(size=12), 99, r) for _ in range(60)]
        self.assertLess(np.mean(np.array(ps) < 0.05), 0.15)

    def test_correlated_boards_detected(self):
        for seed in (5, 6, 7):
            out = tool.run(seed, n_perm=199, n_boot=100)
            first = out["pairs"][0]  # temporal vs heart, both load on the latent skill
            self.assertGreater(first["tau_b"], 0)
            self.assertLessEqual(first["boot_ci95"][0], first["tau_b"])
            self.assertGreaterEqual(first["boot_ci95"][1], first["tau_b"])


if __name__ == "__main__":
    unittest.main()
