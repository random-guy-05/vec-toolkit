import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("dynamics_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestGrowth(unittest.TestCase):
    def _data(self, seed):
        rng = np.random.default_rng(seed)
        counts, state, sp, sa = tool.simulate_counts(1200, 500, rng)
        return rng, tool.log_normalise(counts), state, sp, sa

    def test_scores_separate_planted_states(self):
        for seed in range(4):
            rng, X, state, sp, sa = self._data(seed)
            self.assertGreater(tool.auc(tool.module_score(X, sp, rng), state == 1), 0.92)
            self.assertGreater(tool.auc(tool.module_score(X, sa, rng), state == 2), 0.92)

    def test_control_subtraction_removes_expression_level_offset(self):
        raws, ctrls = [], []
        for seed in range(6):
            rng, X, state, sp, sa = self._data(seed)
            null = rng.choice(np.argsort(X.mean(0))[-200:], 30, replace=False)
            raw = (X[:, null].mean(1) - X.mean()).mean()
            ctrl = tool.module_score(X, null, rng).mean()
            self.assertGreater(raw, 0.8)
            self.assertLess(abs(ctrl), 0.08)
            raws.append(raw)
            ctrls.append(ctrl)
        # one draw of controls is noisy; on average the offset is gone
        self.assertLess(abs(np.mean(ctrls)), 0.1)
        self.assertGreater(np.mean(raws), 1.0)

    def test_rates_are_bounded_and_monotone(self):
        zp = np.linspace(-3, 6, 50)
        b, d, g = tool.rates_from_scores(zp, np.zeros(50))
        self.assertTrue(np.all(np.diff(b) >= 0))
        self.assertTrue(np.all(b >= 0.1) and np.all(b <= 1.5))
        za = np.linspace(-3, 8, 50)
        b2, d2, g2 = tool.rates_from_scores(np.zeros(50), za)
        self.assertTrue(np.all(np.diff(d2) >= 0) and np.all(np.diff(g2) <= 1e-12))

    def test_growth_ordering_and_multiplier(self):
        for seed in range(3):
            rng, X, state, sp, sa = self._data(seed)
            b, d, g = tool.rates_from_scores(tool.module_score(X, sp, rng), tool.module_score(X, sa, rng))
            m = [g[state == i].mean() for i in range(3)]
            self.assertGreater(m[1], m[0])
            self.assertGreater(m[0], m[2])
        self.assertAlmostEqual(float(tool.expected_descendants(0.0, 3.0)), 1.0)
        self.assertAlmostEqual(float(tool.expected_descendants(np.log(2), 1.0)), 2.0)
        self.assertAlmostEqual(float(tool.expected_descendants(-np.log(2), 1.0)), 0.5)

    def test_auc_known_values(self):
        s = np.array([1.0, 2, 3, 4])
        self.assertAlmostEqual(tool.auc(s, np.array([0, 0, 1, 1], bool)), 1.0)
        self.assertAlmostEqual(tool.auc(s, np.array([1, 1, 0, 0], bool)), 0.0)
        self.assertAlmostEqual(tool.auc(s, np.array([1, 0, 0, 1], bool)), 0.5)
        self.assertAlmostEqual(tool.auc(s, np.array([1, 0, 1, 0], bool)), 0.25)
        # ties count one half
        self.assertAlmostEqual(tool.auc(np.array([1.0, 1.0]), np.array([1, 0], bool)), 0.5)
        # agrees with the brute-force pair count
        rng = np.random.default_rng(5)
        for _ in range(5):
            x = rng.integers(0, 6, 40).astype(float)
            y = rng.random(40) < 0.4
            pos, neg = x[y], x[~y]
            brute = ((pos[:, None] > neg[None, :]) + 0.5 * (pos[:, None] == neg[None, :])).mean()
            self.assertAlmostEqual(tool.auc(x, y), brute, places=12)

    def test_robust_z(self):
        x = np.r_[np.random.default_rng(0).normal(5, 2, 2000), [1e6]]
        z = tool.robust_z(x)
        self.assertAlmostEqual(float(np.median(z)), 0.0, places=9)
        self.assertAlmostEqual(float(np.median(np.abs(z)) * 1.4826), 1.0, places=6)

if __name__ == "__main__":
    unittest.main()
