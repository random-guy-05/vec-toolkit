import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestNoisyProxy(unittest.TestCase):
    def test_within_variance_unbiased(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            est = [tool.pooled_within_variance(tool.make_files(rng, 12, 3)[0]) for _ in range(400)]
            self.assertAlmostEqual(np.mean(est), 6.25, delta=0.25)

    def test_equal_replicates_is_plain_ols(self):
        rng = np.random.default_rng(1)
        anc, y = tool.make_files(rng, 10, 4)
        cal = tool.calibrate(anc, y)
        for rule in ("full", "capped"):
            self.assertAlmostEqual(tool.predict(cal, 70.0, 4, rule), tool.predict(cal, 70.0, 4, "plain"), places=8)
        self.assertAlmostEqual(tool.predict(cal, 70.0, 40, "capped"), tool.predict(cal, 70.0, 40, "plain"), places=8)

    def test_no_measurement_noise_noop(self):
        rng = np.random.default_rng(2)
        anc, y = tool.make_files(rng, 10, 3, sd_e=0.0)
        cal = tool.calibrate(anc, y)
        self.assertAlmostEqual(tool.predict(cal, 60.0, 50, "full"), tool.predict(cal, 60.0, 50, "plain"), places=8)

    def test_shrinking_helps_inflating_hurts(self):
        for seed in range(2):
            r1, r30 = tool.simulate(seed, ms=(1, 30), reps=1200)["by_candidate_replicates"]
            self.assertLess(r1["rmse_capped"], r1["rmse_plain"])      # m < R: extra shrinkage helps
            self.assertGreater(r30["rmse_full"], r30["rmse_plain"])   # m > R: de-attenuation backfires
            self.assertAlmostEqual(r30["rmse_capped"], r30["rmse_plain"], places=10)


if __name__ == "__main__":
    unittest.main()
