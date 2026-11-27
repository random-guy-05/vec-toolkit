import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestSaturation(unittest.TestCase):
    def test_local_gain_exact_on_line(self):
        x = np.linspace(0, 10, 15)
        self.assertAlmostEqual(tool.local_gain(x, 3 + 2 * x, 4.0, 5), 2.0, places=6)

    def test_local_gain_tracks_analytic_noise_free(self):
        y = np.linspace(52, 92, 200)
        x = tool.proxy_of_real(y)
        for yr in (60.0, 75.0):
            g = tool.local_gain(x, y, tool.proxy_of_real(yr), 9)
            self.assertAlmostEqual(g / tool.true_gain(yr), 1.0, delta=0.08)

    def test_flags_top_not_bottom(self):
        for seed in range(5):
            c = tool.simulate(seed, n_anchors=30)["candidates"]
            self.assertFalse(c[0]["saturated"])
            self.assertTrue(c[-1]["saturated"] or c[-2]["saturated"])
            self.assertGreater(max(c[-1]["implied_real_sd"], c[-2]["implied_real_sd"]), c[0]["implied_real_sd"])

    def test_linear_relation_never_flags(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            y = rng.uniform(50, 90, 25)
            x = 0.5 * y + rng.normal(0, 0.3, 25)
            rep = tool.saturation_report(x, y, [30.0, 40.0, 44.0], 0.3)
            self.assertFalse(any(r["saturated"] for r in rep["candidates"]))


if __name__ == "__main__":
    unittest.main()
