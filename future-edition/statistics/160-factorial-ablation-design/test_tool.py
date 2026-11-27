import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_160", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestFactorial(unittest.TestCase):
    def test_orthogonal_design(self):
        X, _ = tool.model_matrix(tool.full_factorial(4), 2)
        self.assertTrue(np.allclose(X.T @ X, 16 * np.eye(X.shape[1])))

    def test_noise_free_recovery(self):
        d = tool.full_factorial(4)
        coef = tool.fit_coefficients(d, tool.true_response(d))
        for k, v in tool.TRUE.items():
            self.assertAlmostEqual(coef[k], v, places=10)
        self.assertAlmostEqual(coef["C:D"], 0.0, places=10)

    def test_coefficient_se(self):
        rng = np.random.default_rng(0)
        d = tool.full_factorial(4)
        est = [tool.fit_coefficients(d, tool.true_response(d) + rng.normal(0, 0.6, 16))["A"] for _ in range(3000)]
        self.assertAlmostEqual(np.std(est), 0.6 / 4, delta=0.01)
        self.assertAlmostEqual(np.mean(est), tool.TRUE["A"], delta=0.01)

    def test_factorial_beats_oat_with_interaction(self):
        for seed in (1, 2):
            r = tool.compare(np.random.default_rng(seed), sims=300)
            self.assertGreater(r["factorial"]["p_pick_true_best"], r["oat"]["p_pick_true_best"] + 0.15)
            self.assertLess(r["factorial"]["mean_regret"], r["oat"]["mean_regret"])

    def test_oat_noise_free_misses_pair(self):
        c, eff = tool.oat_choice(np.random.default_rng(0), 4, 3, 0.0)
        self.assertEqual(c[0], -1.0)
        self.assertEqual(c[1], -1.0)
        self.assertAlmostEqual(eff["A"], 2 * (tool.TRUE["A"] - tool.TRUE["A:B"]))


if __name__ == "__main__":
    unittest.main()
