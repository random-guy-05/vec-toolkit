import importlib.util
import math
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("pm_132_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestTimeCourse(unittest.TestCase):
    def test_first_order_half_time_is_ln2_over_k(self):
        t = np.arange(0.1, 20, 0.1)
        for k in (0.3, 0.8, 2.0):
            curve = 1.5 * (1 - np.exp(-k * t))
            self.assertAlmostEqual(tool.half_time(t, curve, 1.5), math.log(2) / k, delta=0.01 * math.log(2) / k + 0.01)

    def test_simulated_direct_gene_matches_closed_form(self):
        t = np.arange(0.5, 12.01, 0.5)
        xd, _ = tool.simulate_cascade(t, np.array([0.7]), np.array([0.7]), np.array([1.0]), np.array([1.0]))
        self.assertAlmostEqual(tool.half_time(t, xd[:, 0], 1.0), math.log(2) / 0.7, delta=0.1)

    def test_cascade_is_always_slower_than_its_regulator(self):
        t = np.arange(0.25, 30, 0.25)
        rng = np.random.default_rng(0)
        for _ in range(5):
            k1, k2 = rng.uniform(0.3, 1.5, 2)
            xd, xi = tool.simulate_cascade(t, np.array([k1]), np.array([k2]), np.array([1.0]), np.array([1.0]))
            self.assertGreater(tool.half_time(t, xi[:, 0], 1.0), tool.half_time(t, xd[:, 0], 1.0))

    def test_two_means_split(self):
        rng = np.random.default_rng(1)
        v = np.concatenate([rng.normal(0, 0.1, 30), rng.normal(2, 0.1, 25)])
        thr, lab = tool.two_means_1d(v)
        self.assertTrue(0.3 < thr < 1.7)
        self.assertEqual(int(lab[:30].sum()), 0)
        self.assertEqual(int(lab[30:].sum()), 25)

    def test_classification_over_seeds(self):
        for seed in range(5):
            out = tool.run_demo(seed)
            self.assertGreater(out["classification_accuracy_on_changed_genes"], 0.9)
            self.assertLessEqual(out["unchanged_called_responding"], 1)
            m = out["median_half_time_hours"]
            self.assertGreater(m["indirect"], 1.5 * m["direct"])
            self.assertAlmostEqual(m["direct"], m["first_order_prediction_median_direct"], delta=0.2)


if __name__ == "__main__":
    unittest.main()
