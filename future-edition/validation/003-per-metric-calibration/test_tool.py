import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestPerMetric(unittest.TestCase):
    def test_noise_free_unequal_slopes(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            Xp, Y = tool.make_files(rng, 10, [0.3, 1.6, 0.8], [40, -30, 10], noise_sd=0.0)
            pp, ya = tool.loo_per_metric(Xp, Y)
            pa, _ = tool.loo_aggregate(Xp, Y)
            self.assertLess(np.max(np.abs(pp - ya)), 1e-8)       # per-metric is exact
            self.assertGreater(np.mean(np.abs(pa - ya)), 0.2)    # aggregate is not

    def test_noise_free_equal_slopes_both_exact(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            Xp, Y = tool.make_files(rng, 8, [0.7, 0.7, 0.7], [5, -3, 9], noise_sd=0.0)
            pa, ya = tool.loo_aggregate(Xp, Y)
            self.assertLess(np.max(np.abs(pa - ya)), 1e-8)

    def test_per_metric_wins_when_slopes_differ(self):
        for seed in range(4):
            r = tool.simulate(seed, reps=10)["unequal_slopes"]
            self.assertLess(r["loo_mae_per_metric_calibration"], r["loo_mae_aggregate_calibration"])

    def test_effective_weights_sum_to_one(self):
        w = tool.effective_proxy_weights([1, 3])
        np.testing.assert_allclose(w, [0.25, 0.75])


if __name__ == "__main__":
    unittest.main()
