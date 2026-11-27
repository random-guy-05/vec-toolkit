import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_141", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestMWUTies(unittest.TestCase):
    def test_rank_sum_and_u_identity(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            x = tool.zero_heavy(rng, 30, 0.4, 1.0)
            y = tool.zero_heavy(rng, 25, 0.4, 1.0)
            r, _ = tool.rankdata(np.r_[x, y])
            self.assertAlmostEqual(r.sum(), 55 * 56 / 2)
            u1 = tool.mann_whitney_u(x, y)["u"]
            u2 = tool.mann_whitney_u(y, x)["u"]
            self.assertAlmostEqual(u1 + u2, 30 * 25)

    def test_tie_corrected_variance_is_exact_permutation_variance(self):
        for seed in range(6):
            rng = np.random.default_rng(seed)
            x = tool.zero_heavy(rng, 6, 0.5, 1.0)
            y = tool.zero_heavy(rng, 5, 0.5, 1.0)
            ex = tool.exact_permutation_u(x, y)
            _, counts = tool.rankdata(np.r_[x, y])
            self.assertAlmostEqual(ex["mean"], 15.0, places=9)
            self.assertAlmostEqual(ex["var"], tool.u_variance(6, 5, counts), places=8)
            self.assertLessEqual(tool.u_variance(6, 5, counts), tool.u_variance(6, 5) + 1e-12)

    def test_no_ties_matches_classic(self):
        rng = np.random.default_rng(1)
        x, y = rng.normal(size=20), rng.normal(size=20)
        a = tool.mann_whitney_u(x, y)
        b = tool.mann_whitney_u(x, y, tie_correction=False)
        self.assertAlmostEqual(a["p"], b["p"], places=12)

    def test_naive_is_conservative_on_zero_heavy_null(self):
        for seed in (0, 1, 2):
            rng = np.random.default_rng(seed)
            t1, zf = tool.rejection_rates(rng, 60, 0.3, 0.3, 0.8, 600)
            self.assertGreater(zf, 0.7)
            self.assertLess(t1["tie_corrected"], 0.08)
            self.assertLess(t1["naive"], t1["tie_corrected"])
            pw, _ = tool.rejection_rates(rng, 60, 0.3, 0.5, 0.8, 400)
            self.assertGreater(pw["tie_corrected"], pw["naive"] + 0.05)


if __name__ == "__main__":
    unittest.main()
