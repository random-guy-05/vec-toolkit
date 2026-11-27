import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestAboveBaseline(unittest.TestCase):
    def test_holm_known(self):
        np.testing.assert_array_equal(tool.holm([0.01, 0.04, 0.03, 0.005], 0.05), [True, False, False, True])
        np.testing.assert_array_equal(tool.holm([0.001, 0.2], 0.05), [True, False])

    def test_plugin_k1_equals_naive_and_grows_with_k(self):
        null = tool.PivotNull(3, n_sim=2000)
        reps = np.array([59.5, 60.0, 60.5])
        _, naive, plug, _ = tool.pvalues([61.0, 62.5], [1, 1], reps, null)
        np.testing.assert_allclose(naive, plug)
        _, _, plug, piv = tool.pvalues([62.0] * 3, [1, 10, 40], reps, null)
        self.assertTrue(plug[0] < plug[1] < plug[2])
        self.assertTrue(piv[0] < piv[1] < piv[2])

    def test_pivot_is_location_scale_invariant(self):
        null = tool.PivotNull(8, n_sim=5000)
        reps = np.random.default_rng(1).normal(0, 1, 8)
        a = tool.pvalues([2.0, 3.0], [5, 20], reps, null)[3]
        b = tool.pvalues([2.0 * 7 + 100, 3.0 * 7 + 100], [5, 20], reps * 7 + 100, null)[3]
        np.testing.assert_allclose(a, b)

    def test_pivot_null_uniform(self):
        null = tool.PivotNull(12, n_sim=20000, seed=5)
        rng = np.random.default_rng(6)
        ps = []
        for _ in range(1500):
            r = rng.normal(0, 1, 12)
            ps.append(tool.pvalues([rng.normal(size=10).max()], [10], r, null)[3][0])
        self.assertAlmostEqual(np.mean(np.array(ps) < 0.1), 0.1, delta=0.025)

    def test_familywise_error(self):
        for seed in (1, 2):
            fw = tool.run(seed, n_sim=300)["familywise_error_global_null"]
            self.assertLessEqual(fw["pivot"], 0.09)
            self.assertGreater(fw["naive"], 0.4)
            self.assertGreater(fw["plug_in"], fw["pivot"])

    def test_power(self):
        for seed in (3, 4, 5, 7):
            out = tool.run(seed, n_sim=5)
            self.assertGreaterEqual(out["n_declared"]["pivot"], 1)
            for r in out["table"]:
                if r["above_baseline_holm"]:
                    self.assertTrue(r["truly_above"])


if __name__ == "__main__":
    unittest.main()
