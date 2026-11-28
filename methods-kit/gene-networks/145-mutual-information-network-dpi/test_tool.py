import importlib.util
import math
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gn_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestMiDpi(unittest.TestCase):
    def test_inverse_normal_cdf(self):
        for p, z in ((0.5, 0.0), (0.975, 1.959963984540054), (0.001, -3.090232306167813), (0.9, 1.2815515655446004)):
            self.assertAlmostEqual(float(tool._ndtri(np.array([p]))[0]), z, places=6)

    def test_gaussian_mi_closed_form(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            for rho in (0.3, 0.6, 0.85):
                a = rng.normal(size=6000)
                b = rho * a + np.sqrt(1 - rho ** 2) * rng.normal(size=6000)
                exact = -0.5 * math.log(1 - rho ** 2)
                self.assertAlmostEqual(tool.mi_gaussian_copula(a, b), exact, delta=0.03)
                self.assertLess(abs(tool.mi_binned(a, b, 10) - exact), 0.13 * exact + 0.02)   # binning loses a little at high MI

    def test_independent_pair_near_zero_and_invariant_to_monotone_maps(self):
        rng = np.random.default_rng(0)
        a, b = rng.normal(size=3000), rng.normal(size=3000)
        self.assertLess(abs(tool.mi_binned(a, b, 8)), 0.01)
        c = 0.7 * a + rng.normal(size=3000)
        self.assertAlmostEqual(tool.mi_binned(a, c, 8), tool.mi_binned(np.exp(a), c ** 3, 8), places=12)
        self.assertAlmostEqual(tool.mi_gaussian_copula(a, c), tool.mi_gaussian_copula(np.exp(a), c ** 3), places=12)

    def test_mi_sees_nonlinear_dependence_correlation_misses(self):
        rng = np.random.default_rng(1)
        x = rng.normal(size=5000)
        y = x ** 2 + 0.1 * rng.normal(size=5000)
        self.assertGreater(tool.mi_binned(x, y, 10), 0.5)
        self.assertLess(tool.mi_gaussian_copula(x, y), 0.01)

    def test_dpi_matches_brute_force(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            M = rng.random((14, 14))
            M = np.triu(M, 1)
            M = M + M.T
            A = tool.threshold_graph(M, 0.35)
            for tol in (0.0, 0.2):
                self.assertTrue(np.array_equal(tool.dpi_prune(M, A, tol), tool.dpi_prune_bruteforce(M, A, tol)))

    def test_dpi_removes_the_indirect_edge_of_a_triangle(self):
        M = np.array([[0, .5, .2], [.5, 0, .4], [.2, .4, 0]])
        A = tool.threshold_graph(M, 0.1)
        K = tool.dpi_prune(M, A)
        self.assertFalse(K[0, 2])
        self.assertTrue(K[0, 1] and K[1, 2])

    def test_dpi_improves_precision_on_chains(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X, truth = tool.simulate_chains(rng)
            M = tool.mi_matrix(X, tool.mi_binned, bins=8)
            A = tool.threshold_graph(M, 0.1)
            before, after = tool.edge_stats(A, truth), tool.edge_stats(tool.dpi_prune(M, A, 0.1), truth)
            self.assertLess(before["precision"], 0.6)
            self.assertGreater(after["precision"], 0.9)
            self.assertGreater(after["recall"], 0.9)


if __name__ == "__main__":
    unittest.main()
