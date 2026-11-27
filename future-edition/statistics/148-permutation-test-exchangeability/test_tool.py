import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_148", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestPermutation(unittest.TestCase):
    def test_p_floor_and_range(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            v = np.r_[np.zeros(15), np.full(15, 9.0)]
            m = np.arange(30) >= 15
            _, p = tool.permutation_test(v, m, rng, n_perm=99)
            self.assertAlmostEqual(p, 0.01)

    def test_stratified_masks_preserve_counts(self):
        rng = np.random.default_rng(1)
        strata = rng.integers(0, 3, 60)
        mask = rng.random(60) < 0.4
        masks = tool.permuted_masks(mask, rng, 50, strata)
        for s in range(3):
            self.assertTrue(np.all(masks[:, strata == s].sum(1) == mask[strata == s].sum()))
        self.assertFalse(np.all(masks == mask))

    def test_monte_carlo_approaches_exact(self):
        rng = np.random.default_rng(2)
        v = rng.normal(size=12) + np.r_[np.zeros(6), np.full(6, 0.8)]
        m = np.arange(12) >= 6
        exact = tool.exact_permutation_p(v, m)
        _, mc = tool.permutation_test(v, m, rng, n_perm=20000)
        self.assertAlmostEqual(mc, exact, delta=0.01)

    def test_calibration_and_confounding(self):
        for seed in (3, 4):
            rng = np.random.default_rng(seed)
            un, st, nul = [], [], []
            for _ in range(120):
                v, lab, stage = tool.confounded_sample(rng)
                un.append(tool.permutation_test(v, lab, rng, n_perm=99)[1] <= 0.05)
                st.append(tool.permutation_test(v, lab, rng, n_perm=99, strata=stage)[1] <= 0.05)
                nul.append(tool.permutation_test(rng.normal(size=30), np.arange(30) < 15, rng, n_perm=99)[1])
            self.assertGreater(np.mean(un), 0.5)
            self.assertLess(np.mean(st), 0.11)
            self.assertAlmostEqual(np.mean(nul), 0.5, delta=0.07)


if __name__ == "__main__":
    unittest.main()
