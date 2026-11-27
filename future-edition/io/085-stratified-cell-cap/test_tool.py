import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_085_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 5)


class TestCap(unittest.TestCase):
    def test_quota_rule(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            counts = rng.integers(0, 500, 12)
            for total in (0, 1, 17, int(counts.sum() // 3), int(counts.sum())):
                a = T.apportion(counts, total)
                q = total * counts / counts.sum()
                self.assertEqual(a.sum(), total)
                self.assertTrue(np.all(a >= np.floor(q)) and np.all(a <= np.ceil(q)))

    def test_min_per_group(self):
        a = T.apportion([1000, 1000, 2, 1], 10, min_per_group=1)
        self.assertEqual(a.sum(), 10); self.assertTrue(np.all(a >= 1))

    def test_stratified_cap_properties(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            lab, C = T.make_embryo(rng, 4000)
            idx = T.stratified_cap(lab, 500, C, rng=s)
            self.assertEqual(len(idx), 500)
            self.assertEqual(len(np.unique(idx)), 500)
            g, inv = np.unique(lab, return_inverse=True)
            got = np.bincount(inv.ravel()[idx], minlength=len(g))
            q = 500 * np.bincount(inv.ravel(), minlength=len(g)) / 4000
            self.assertTrue(np.all(np.abs(got - q) <= 1 + 1e-9))
            self.assertTrue(np.array_equal(idx, T.stratified_cap(lab, 500, C, rng=s)))  # deterministic

    def test_beats_uniform(self):
        for s in (0, 7):
            r = T.run(s, n=8000, cap=1000, reps=8)
            self.assertLess(r["composition_l1_ratio"], 0.3)
            self.assertLess(r["density_l1_ratio_same_grid"], 0.5)
            self.assertLess(r["density_l1_ratio_shifted_grid"], 1.0)
            self.assertGreaterEqual(r["stratified"]["rare_kept_min"], int(np.floor(r["rare_expected_quota"])))


if __name__ == "__main__":
    unittest.main()
