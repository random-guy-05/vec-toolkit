import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("pm_136_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestLinearSEM(unittest.TestCase):
    def test_total_effects_sum_paths(self):
        for seed in range(3):
            B = tool.random_dag(np.random.default_rng(seed))
            S = sum(np.linalg.matrix_power(B, p) for p in range(len(B)))
            np.testing.assert_allclose(tool.total_effects(B), S, atol=1e-10)

    def test_dag_knockout_is_total_effect_times_change(self):
        for seed in range(3):
            B = tool.random_dag(np.random.default_rng(seed))
            c = np.full(len(B), 2.0)
            m = tool.observational_mean(B, c)
            for k in (1, 4):
                d = tool.knockout_mean(B, c, k, 0.0) - m
                np.testing.assert_allclose(d, tool.total_effects(B)[:, k] * (0.0 - m[k]), atol=1e-10)
                self.assertTrue(np.allclose(d[~tool.descendants(B, k) & (np.arange(len(B)) != k)], 0))

    def test_simulated_knockout_matches_formula(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            B = tool.random_dag(rng)
            c, sd = np.full(len(B), 2.0), np.full(len(B), 0.5)
            X = tool.simulate(B, c, sd, 20000, rng, knockout=1, value=0.0)
            np.testing.assert_allclose(X.mean(0), tool.knockout_mean(B, c, 1, 0.0), atol=0.05)
            self.assertTrue(np.all(X[:, 1] == 0.0))

    def test_fit_recovers_B_and_beats_correlation_over_seeds(self):
        for seed in range(4):
            out = tool.run_demo(seed)
            self.assertLess(out["max_abs_error_B_hat"], 0.1)
            e = out["mean_abs_error_vs_true_change"]
            self.assertLess(e["non_descendants"]["sem"], 1e-6)
            self.assertGreater(e["non_descendants"]["marginal_regression"], 0.5)
            self.assertLess(e["descendants"]["sem"], e["descendants"]["marginal_regression"])
            self.assertLess(e["descendants"]["sem"], 0.15)

    def test_feedback_loop_matches_clamped_iteration(self):
        B = np.array([[0.0, 0.0, -0.5], [0.6, 0.0, 0.0], [0.0, 0.7, 0.0]])  # 0 -> 1 -> 2 -| 0
        c = np.array([1.0, 0.5, 0.2])
        x = np.zeros(3)
        for _ in range(500):
            x = B @ x + c
            x[1] = 0.0
        np.testing.assert_allclose(tool.knockout_mean(B, c, 1, 0.0), x, atol=1e-10)
        with self.assertRaises(ValueError):
            tool.total_effects(np.array([[0.0, 1.2], [1.0, 0.0]]))


if __name__ == "__main__":
    unittest.main()
