import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("pm_131_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestIV(unittest.TestCase):
    def test_2sls_unbiased_ols_biased(self):
        iv, ols = [], []
        for seed in range(10):
            rng = np.random.default_rng(seed)
            y, x, Z = tool.simulate(rng)
            iv.append(tool.two_stage_ls(y, x, Z)[0])
            ols.append(tool.ols_slope(y, x))
        self.assertAlmostEqual(float(np.mean(iv)), 0.5, delta=0.06)
        self.assertGreater(np.mean(ols) - 0.5, 0.15)

    def test_wald_equals_2sls_for_one_binary_instrument(self):
        rng = np.random.default_rng(1)
        y, x, Z = tool.simulate(rng, efficiencies=(0.8,))
        self.assertAlmostEqual(tool.two_stage_ls(y, x, Z)[0], tool.wald(y, x, Z[:, 0]), places=8)

    def test_interval_coverage(self):
        hit = 0
        reps = 60
        for seed in range(reps):
            rng = np.random.default_rng(1000 + seed)
            y, x, Z = tool.simulate(rng, n=4000)
            b, se, _ = tool.two_stage_ls(y, x, Z)
            hit += abs(b - 0.5) < 1.96 * se
        self.assertGreater(hit / reps, 0.85)

    def test_weak_instrument_moves_towards_ols(self):
        strong, weak, f_weak, f_strong = [], [], [], []
        for seed in range(30):
            rng = np.random.default_rng(seed)
            y, x, Z = tool.simulate(rng, efficiencies=(0.8,), n=3000)
            b, _, f = tool.two_stage_ls(y, x, Z)
            strong.append(b)
            f_strong.append(f)
            y, x, Z = tool.simulate(rng, efficiencies=(0.05,), n=3000)
            b, _, f = tool.two_stage_ls(y, x, Z)
            weak.append(b)
            f_weak.append(f)
        self.assertLess(np.mean(f_weak), 10)
        self.assertGreater(np.mean(f_strong), 50)
        self.assertGreater(abs(np.mean(weak) - 0.5), abs(np.mean(strong) - 0.5))

    def test_first_stage_F_formula_known_case(self):
        # perfectly predicted x gives a huge F; unrelated instrument gives F near 1
        rng = np.random.default_rng(2)
        z = rng.integers(0, 2, 2000).astype(float)
        x = 3 * z + rng.normal(0, 1e-3, 2000)
        y = x + rng.normal(0, 1, 2000)
        self.assertGreater(tool.two_stage_ls(y, x, z[:, None])[2], 1e6)
        x2 = rng.normal(size=2000)
        self.assertLess(tool.two_stage_ls(y, x2, z[:, None])[2], 10)


if __name__ == "__main__":
    unittest.main()
