import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("cellstates_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestStability(unittest.TestCase):
    def test_four_states_stable_at_true_resolution(self):
        for seed in range(3):
            X, _ = tool.make_blobs(np.random.default_rng(seed), 4, 60, 10, 2.0)
            s, c = tool.subsample_stability(X, 1.0, seed=seed)
            self.assertGreater(s, 0.9)
            self.assertAlmostEqual(c, 4.0, delta=0.5)

    def test_over_resolved_is_less_stable(self):
        for seed in range(3):
            X, _ = tool.make_blobs(np.random.default_rng(seed), 4, 60, 10, 2.0)
            s_ok, _ = tool.subsample_stability(X, 1.0, seed=seed)
            s_hi, c_hi = tool.subsample_stability(X, 8.0, seed=seed)
            self.assertGreater(c_hi, 8)
            self.assertLess(s_hi, s_ok - 0.2)

    def test_homogeneous_population_has_no_stable_split(self):
        for seed in range(3):
            X = np.random.default_rng(seed).normal(0, 1, (240, 10))
            s, c = tool.subsample_stability(X, 1.0, seed=seed)
            self.assertGreater(c, 2)
            self.assertLess(s, 0.8)

    def test_pick_rule(self):
        self.assertEqual(tool.pick_resolution([0.1, 1, 2, 4], [1.0, 0.95, 0.9, 0.4], 0.85), 2)
        self.assertIsNone(tool.pick_resolution([1, 2], [0.2, 0.1], 0.85))

    def test_ari_invariances(self):
        rng = np.random.default_rng(0)
        a = rng.integers(0, 4, 200)
        self.assertEqual(tool.ari(a, (a + 1) % 4 + 10), 1.0)   # label names do not matter
        self.assertLess(abs(tool.ari(a, rng.integers(0, 4, 200))), 0.05)

    def test_demo_runs(self):
        out = tool.run_demo(2)
        self.assertEqual(out["four_planted_states"]["clusters_at_choice"] >= 2, True)


if __name__ == "__main__":
    unittest.main()
