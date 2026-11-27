import math
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestResolution(unittest.TestCase):
    def test_closed_form_matches_simulation(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            n = 20000
            g = 3.0
            e1, e2 = rng.normal(0, 1.5, n), rng.normal(0, 1.5, n)
            emp = np.mean(0.7 * g + e1 - e2 > 0)
            self.assertAlmostEqual(emp, tool.model_concordance(g, 0.7, 1.5), delta=0.015)

    def test_resolution_definition(self):
        d = tool.resolution(0.5, 2.0)
        self.assertAlmostEqual(tool.model_concordance(d, 0.5, 2.0), 0.9, places=6)
        self.assertAlmostEqual(tool.resolution(0.5, 4.0), 2 * d, places=6)

    def test_estimate_converges(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            real = rng.uniform(50, 90, 4000)
            proxy = 3 + 0.8 * real + rng.normal(0, 1.0, real.size)
            est = tool.estimate_from_anchors(real, proxy)
            self.assertAlmostEqual(est["delta"], tool.resolution(0.8, 1.0), delta=0.06)

    def test_concordance_increases_with_gap(self):
        for seed in range(3):
            r = tool.simulate(seed, n_pool=600)["pool_check"]
            self.assertLess(r[0]["concordance"], r[-1]["concordance"])

    def test_ppf(self):
        self.assertAlmostEqual(tool.norm_ppf(0.975), 1.959964, places=4)


if __name__ == "__main__":
    unittest.main()
