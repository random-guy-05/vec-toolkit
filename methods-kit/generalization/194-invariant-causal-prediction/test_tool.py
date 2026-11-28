import importlib.util
import math
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestSpecialFunctions(unittest.TestCase):
    def test_betainc_known_values(self):
        self.assertAlmostEqual(tool.betainc(1, 1, 0.3), 0.3, places=12)
        self.assertAlmostEqual(tool.betainc(2, 3, 0.5), 0.6875, places=10)       # closed form
        self.assertAlmostEqual(tool.betainc(0.5, 0.5, 0.5), 0.5, places=10)
        self.assertAlmostEqual(tool.betainc(3, 3, 0.2) + tool.betainc(3, 3, 0.8), 1.0, places=10)

    def test_t_pvalue_cauchy_and_large_df(self):
        # df = 1 is the Cauchy: two-sided p = 1 - (2/pi) atan(t)
        for t in (0.5, 1.0, 3.0):
            self.assertAlmostEqual(tool.t_pvalue(t, 1), 1 - 2 / math.pi * math.atan(t), places=10)
        self.assertAlmostEqual(tool.t_pvalue(1.959964, 100000), 0.05, places=3)

    def test_f_cdf(self):
        self.assertAlmostEqual(tool.f_cdf(1.0, 7, 7), 0.5, places=10)
        self.assertAlmostEqual(tool.f_cdf(2.0, 2, 2), 2 / 3, places=10)          # F(2,2): cdf = f / (1 + f)


class TestICP(unittest.TestCase):
    def test_estimate_never_contains_a_non_parent_beyond_alpha(self):
        ok, hit = 0, 0
        for s in range(60):
            X, y, env = tool.simulate(np.random.default_rng(s))
            est = tool.icp(X, y, env)["estimate"]
            ok += set(est) <= {0, 1}
            hit += est == (0, 1)
        self.assertGreaterEqual(ok / 60, 0.9)          # guarantee: >= 1 - alpha = 0.95, minus sampling noise
        self.assertGreaterEqual(hit / 60, 0.6)

    def test_pooled_regression_uses_the_child(self):
        X, y, env = tool.simulate(np.random.default_rng(0), n=2000)
        A = np.c_[np.ones(len(y)), X]
        w = np.linalg.lstsq(A, y, rcond=None)[0][1:]
        self.assertGreater(abs(w[2]), 0.2)             # x3 is predictive but not a parent

    def test_identical_environments_give_empty_estimate(self):
        for s in range(15):
            X, y, env = tool.simulate(np.random.default_rng(s), envs=("obs",) * 4)
            self.assertEqual(tool.icp(X, y, env)["estimate"], ())

    def test_true_parent_set_is_accepted_and_children_alone_are_not(self):
        acc = 0
        for s in range(40):
            X, y, env = tool.simulate(np.random.default_rng(s))
            acc += tool.invariance_pvalue(X, y, env, (0, 1)) > 0.05
        self.assertGreaterEqual(acc, 36)
        X, y, env = tool.simulate(np.random.default_rng(1), n=800)
        self.assertLess(tool.invariance_pvalue(X, y, env, (2,)), 1e-3)
        self.assertLess(tool.invariance_pvalue(X, y, env, ()), 1e-3)

    def test_null_pvalues_not_anticonservative(self):
        p = []
        for s in range(1000):
            rng = np.random.default_rng(s)
            X = rng.normal(size=(300, 2))
            y = X[:, 0] + rng.normal(size=300)
            env = np.repeat(np.arange(3), 100)
            p.append(tool.invariance_pvalue(X, y, env, (0,)))
        self.assertLess(np.mean(np.array(p) < 0.05), 0.065)    # nominal 0.05; Bonferroni makes it conservative


if __name__ == "__main__":
    unittest.main()
