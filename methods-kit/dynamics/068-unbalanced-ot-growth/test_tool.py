import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("dynamics_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestUnbalancedOT(unittest.TestCase):
    def _data(self, seed, n=150):
        rng = np.random.default_rng(seed)
        X1, X2, lab = tool.two_population_data(n, n, 3.0, 1.0, rng)
        C = tool.sq_cost(X1, X2)
        C /= np.median(C)
        a = np.full(len(X1), 1 / len(X1))
        b = np.full(len(X2), 1 / len(X1))
        return X1, X2, lab, C, a, b

    def _ratio(self, pi, a, lab):
        g = tool.growth_from_plan(pi, a)
        return g[lab == 0].mean() / g[lab == 1].mean()

    def test_single_pair_closed_form(self):
        rng = np.random.default_rng(0)
        for _ in range(6):
            a, b, c = rng.uniform(0.1, 3, 3)
            eps, la, lb = rng.uniform(0.05, 0.5), rng.uniform(0.2, 5), rng.uniform(0.2, 5)
            x = tool.unbalanced_sinkhorn(np.array([a]), np.array([b]), np.array([[c]]), eps, la, lb)[0, 0]
            self.assertAlmostEqual(x, np.exp((la * np.log(a) + lb * np.log(b) - c) / (eps + la + lb)), places=9)

    def test_equal_penalties_give_geometric_mean_mass(self):
        x = tool.unbalanced_sinkhorn(np.array([0.5]), np.array([2.0]), np.array([[0.0]]), 0.3, 5.0)[0, 0]
        self.assertAlmostEqual(x, 1.0, places=6)

    def test_balanced_limit_matches_marginals(self):
        rng = np.random.default_rng(1)
        X, Y = rng.normal(size=(40, 2)), rng.normal(size=(50, 2))
        C = tool.sq_cost(X, Y)
        a, b = np.full(40, 1 / 40), np.full(50, 1 / 50)
        pi = tool.unbalanced_sinkhorn(a, b, C, 0.1, np.inf, n_iter=5000)
        np.testing.assert_allclose(pi.sum(1), a, atol=1e-7)
        np.testing.assert_allclose(pi.sum(0), b, atol=1e-7)

    def test_recovers_planted_growth_when_descendants_are_fixed(self):
        for seed in range(4):
            X1, X2, lab, C, a, b = self._data(seed)
            r = self._ratio(tool.unbalanced_sinkhorn(a, b, C, 0.05, 0.01, 100.0), a, lab)
            self.assertTrue(2.7 < r < 3.3, r)
            # balanced transport with normalised masses cannot see it
            pib = tool.unbalanced_sinkhorn(a, np.full(len(X2), 1 / len(X2)), C, 0.05, np.inf)
            self.assertAlmostEqual(self._ratio(pib, a, lab), 1.0, delta=0.1)

    def test_equal_penalties_underestimate_the_growth_ratio(self):
        for seed in range(3):
            X1, X2, lab, C, a, b = self._data(seed)
            r = self._ratio(tool.unbalanced_sinkhorn(a, b, C, 0.05, 1.0), a, lab)
            self.assertTrue(1.0 < r < 2.2, r)

    def test_growth_estimate_sharpens_as_ancestor_penalty_falls(self):
        X1, X2, lab, C, a, b = self._data(2, n=120)
        ratios = [self._ratio(tool.unbalanced_sinkhorn(a, b, C, 0.05, la, 100.0), a, lab) for la in (10.0, 1.0, 0.1)]
        self.assertLess(ratios[0], ratios[1])
        self.assertLess(ratios[1], ratios[2])

    def test_transpose_symmetry(self):
        rng = np.random.default_rng(3)
        X, Y = rng.normal(size=(30, 2)), rng.normal(size=(35, 2))
        C = tool.sq_cost(X, Y)
        a, b = rng.uniform(0.5, 2, 30), rng.uniform(0.5, 2, 35)
        p1 = tool.unbalanced_sinkhorn(a, b, C, 0.2, 1.0, 4.0)
        p2 = tool.unbalanced_sinkhorn(b, a, C.T, 0.2, 4.0, 1.0)
        np.testing.assert_allclose(p1, p2.T, atol=1e-8)

if __name__ == "__main__":
    unittest.main()
