import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestCallCells(unittest.TestCase):
    def test_dm_loglik_closed_forms(self):
        ap = np.array([1.0, 1.0])
        ll = tool.dm_loglik(np.array([[2.0, 0.0], [1.0, 1.0], [0.0, 2.0]]), ap)
        # pmf = coefficient * exp(ll): (2,0) -> 1 * 1/3, (1,1) -> 2 * 1/6, (0,2) -> 1/3; they sum to 1
        self.assertTrue(np.allclose(np.exp(ll) * np.array([1, 2, 1]), [1 / 3, 1 / 3, 1 / 3]))
        p = np.array([0.5, 0.3, 0.2])
        X = np.array([[3.0, 1.0, 0.0], [0.0, 2.0, 2.0]])
        self.assertTrue(np.allclose(tool.dm_loglik(X, 1e9 * p) - tool.dm_loglik(X, 1e9 * p)[0], tool.multinomial_loglik(X, p) - tool.multinomial_loglik(X, p)[0], atol=1e-4))

    def test_bh_matches_definition(self):
        rng = np.random.default_rng(0)
        for _ in range(5):
            p = rng.random(30) ** 2
            q = tool.benjamini_hochberg(p)
            for i in range(30):
                m = min(1.0, min(p[j] * 30 / (np.sum(p <= p[j])) for j in range(30) if p[j] >= p[i]))
                self.assertAlmostEqual(q[i], m, places=12)

    def test_knee_sits_between_cells_and_empties(self):
        for seed in range(1, 5):
            X, kind = tool.simulate(seed)
            knee = tool.knee_point(X.sum(1))
            tot = X.sum(1)
            self.assertLess(knee, tot[kind == 1].min())
            self.assertGreater(knee, tot[kind == 2].max())

    def test_profile_test_rescues_small_cells_without_calling_empties(self):
        for seed in range(1, 4):
            X, kind = tool.simulate(seed)
            res = tool.call_cells(X, seed=seed)
            called = res["called"]
            by_knee = X.sum(1) >= res["knee"]
            self.assertLess(by_knee[kind == 2].mean(), 0.05)
            self.assertGreater(called[kind == 2].mean(), 0.9)
            self.assertGreater(called[kind == 1].mean(), 0.99)
            fdp = (called & (kind == 0)).sum() / called.sum()
            self.assertLess(fdp, 0.05)

    def test_empty_droplet_pvalues_are_roughly_uniform(self):
        X, kind = tool.simulate(3)
        res = tool.call_cells(X, seed=3)
        p_empty = res["p"][kind[res["candidates"]] == 0]
        self.assertGreater(len(p_empty), 100)
        self.assertAlmostEqual(float(p_empty.mean()), 0.5, delta=0.1)
        self.assertLess(float((p_empty <= 0.05).mean()), 0.12)

    def test_concentration_fit_finds_generating_value(self):
        X, kind = tool.simulate(5)
        tot = X.sum(1)
        p, _ = tool.ambient_from_low_barcodes(X, 25)
        self.assertIn(tool.fit_concentration(X[tot <= 25], p), (200.0, 500.0))


if __name__ == "__main__":
    unittest.main()
