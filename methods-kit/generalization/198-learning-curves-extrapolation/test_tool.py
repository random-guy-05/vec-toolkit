import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

SMALL = np.array([30, 40, 60, 80, 120, 160])


class TestLearningCurves(unittest.TestCase):
    def test_recovers_planted_power_law(self):
        n = np.array([20, 40, 80, 160, 320, 640])
        for a, b, c in ((0.1, 2.0, 0.5), (0.0, 5.0, 1.0), (0.3, 0.8, 0.3)):
            f = tool.fit_power_law(n, a + b * n ** -c)
            self.assertAlmostEqual(f["a"], a, delta=2e-3)
            self.assertAlmostEqual(f["c"], c, delta=0.01 * c + 2e-3)

    def test_ols_formula_matches_simulation(self):
        task = tool.ols_task()
        m, se = tool.learning_curve(task, [25, 60], 800, 3)
        exact = tool.ols_expected_mse(np.array([25, 60]), 10, 1.0)
        self.assertTrue(np.all(np.abs(m - exact) < 3.5 * se), (m, exact, se))

    def test_fit_on_exact_ols_curve_extrapolates(self):
        big = np.array([640, 1280, 5000])
        # sizes well above the 11 parameters: the power law is a good description
        f = tool.fit_power_law(2 * SMALL, tool.ols_expected_mse(2 * SMALL, 10, 1.0))
        self.assertAlmostEqual(f["a"], 1.0, delta=0.015)
        self.assertTrue(np.allclose(tool.predict(f, big), tool.ols_expected_mse(big, 10, 1.0), rtol=0.01))
        # sizes close to the parameter count: the true curve is steeper than any power law,
        # and the fitted floor comes out too high (a conservative error, not an optimistic one)
        f = tool.fit_power_law(SMALL, tool.ols_expected_mse(SMALL, 10, 1.0))
        self.assertGreater(f["a"], 1.02)
        self.assertTrue(np.all(tool.predict(f, big) > tool.ols_expected_mse(big, 10, 1.0)))

    def test_noisy_curves_extrapolate_and_no_asymptote_overpromises(self):
        task, big = tool.ols_task(), np.array([640])
        exact = tool.ols_expected_mse(big, 10, 1.0)[0]
        for seed in range(5):
            m, se = tool.learning_curve(task, SMALL, 40, seed)
            f = tool.fit_power_law(SMALL, m, 1 / se ** 2)
            f0 = tool.fit_power_law(SMALL, m, 1 / se ** 2, with_asymptote=False)
            self.assertAlmostEqual(tool.predict(f, big)[0], exact, delta=0.04)
            self.assertLess(tool.predict(f0, big)[0], exact - 0.08)          # promises error below the noise floor
            self.assertAlmostEqual(f["a"], 1.0, delta=0.08)

    def test_classification_asymptote_near_bayes_error(self):
        task, floor = tool.lda_task(), tool.bayes_error(2.0)
        a = []
        for seed in range(5):
            m, se = tool.learning_curve(task, SMALL, 40, seed)
            a.append(tool.fit_power_law(SMALL, m, 1 / se ** 2)["a"])
        self.assertAlmostEqual(np.median(a), floor, delta=0.025)
        self.assertGreater(np.median(a), floor - 0.01)               # the floor is not undercut
        self.assertAlmostEqual(floor, 0.158655, places=5)            # Phi(-1)

    def test_samples_needed_inverts_prediction(self):
        f = {"a": 0.1, "b": 3.0, "c": 0.7}
        for target in (0.2, 0.15, 0.11):
            n = tool.samples_needed(f, target)
            self.assertAlmostEqual(float(tool.predict(f, n)), target, places=10)
        self.assertEqual(tool.samples_needed(f, 0.1), float("inf"))

    def test_parameters_stay_non_negative(self):
        n = np.array([10, 20, 40, 80])
        f = tool.fit_power_law(n, np.array([0.30, 0.31, 0.33, 0.35]))           # error rising with n
        self.assertGreaterEqual(f["a"], 0.0)
        self.assertGreaterEqual(f["b"], 0.0)
        f = tool.fit_power_law(n, 1.0 * n ** -0.5 - 0.05)                     # would need a < 0
        self.assertGreaterEqual(f["a"], 0.0)


if __name__ == "__main__":
    unittest.main()
