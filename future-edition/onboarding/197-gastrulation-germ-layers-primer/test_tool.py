import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestGastrulation(unittest.TestCase):
    def test_stochastic_rows_and_conservation(self):
        P = tool.transition_matrix()
        np.testing.assert_allclose(P.sum(1), 1.0)
        E = tool.expected_composition(P, 20)
        np.testing.assert_allclose(E.sum(1), 1.0)

    def test_matrix_power_closed_form(self):
        P = tool.transition_matrix()
        E = tool.expected_composition(P, 7)
        np.testing.assert_allclose(E[7], np.array([1.0, 0, 0, 0, 0]) @ np.linalg.matrix_power(P, 7))

    def test_epiblast_decays_geometrically(self):
        P = tool.transition_matrix()
        E = tool.expected_composition(P, 10)
        np.testing.assert_allclose(E[:, 0], P[0, 0] ** np.arange(11))
        for j in (2, 3, 4):
            self.assertTrue(np.all(np.diff(E[:, j]) >= -1e-15))

    def test_simulation_matches_expectation(self):
        for s in range(5):
            self.assertLess(tool.run(s)["simulated_vs_expected_max_abs_diff"], 0.04)

    def test_lineage_order(self):
        f = tool.run(0)["first_day_above_5pct"]
        self.assertLessEqual(f["primitive_streak"], f["mesoderm"])
        self.assertLessEqual(f["mesoderm"], f["definitive_endoderm"])

    def test_long_run_absorption(self):
        P = tool.transition_matrix()
        E = tool.expected_composition(P, 400)[-1]
        # fraction through the streak = a/(a+b); split meso:endo = 0.55:0.15
        a, b = 0.18, 0.10
        self.assertAlmostEqual(E[4], b / (a + b), places=6)
        self.assertAlmostEqual(E[2], a / (a + b) * 0.55 / 0.70, places=6)


if __name__ == "__main__":
    unittest.main()
