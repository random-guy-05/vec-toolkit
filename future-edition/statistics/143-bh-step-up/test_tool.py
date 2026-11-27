import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_143", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestBH(unittest.TestCase):
    def test_closed_form_example(self):
        q = tool.bh_adjust([0.01, 0.02, 0.03, 0.04, 0.05])
        self.assertTrue(np.allclose(q, 0.05))
        self.assertTrue(np.allclose(tool.holm_adjust([0.01, 0.02, 0.03]), [0.03, 0.04, 0.04]))

    def test_adjusted_matches_step_up_and_order_invariance(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            p = np.r_[rng.random(200), rng.random(30) * 1e-3]
            q = tool.bh_adjust(p)
            self.assertEqual(int(np.sum(q <= 0.05)), tool.bh_reject_count(p, 0.05))
            perm = rng.permutation(p.size)
            self.assertTrue(np.allclose(tool.bh_adjust(p[perm]), q[perm]))
            self.assertTrue(np.all(tool.holm_adjust(p) >= q - 1e-12))
            self.assertTrue(np.all(tool.by_adjust(p) >= q - 1e-12))

    def test_error_rates(self):
        for seed in (1, 2):
            rng = np.random.default_rng(seed)
            r = tool.simulate(rng, reps=150)
            self.assertLess(r["bh"]["fdr"], 0.045 + 0.015)
            self.assertLess(r["holm"]["fwer"], 0.05 + 0.04)
            self.assertGreater(r["bh"]["power"], r["holm"]["power"])
            self.assertGreater(r["unadjusted_p<0.05"]["fdr"], 0.2)
            self.assertLessEqual(r["by"]["fdr"], r["bh"]["fdr"] + 1e-12)


if __name__ == "__main__":
    unittest.main()
