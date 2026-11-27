import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_157", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestMeff(unittest.TestCase):
    def test_limits(self):
        self.assertAlmostEqual(tool.nyholt_meff(np.eye(7)), 7.0)
        self.assertAlmostEqual(tool.li_ji_meff(np.eye(7)), 7.0)
        ones = np.ones((7, 7))
        self.assertAlmostEqual(tool.nyholt_meff(ones), 1.0)
        self.assertAlmostEqual(tool.li_ji_meff(ones), 1.0)

    def test_between_bounds_and_ordering(self):
        c = tool.two_factor_corr()
        for f in (tool.nyholt_meff, tool.li_ji_meff):
            self.assertTrue(1.0 <= f(c) <= 7.0)
        self.assertGreater(tool.nyholt_meff(tool.two_factor_corr(0.3, 0.3, 0.0)),
                           tool.nyholt_meff(tool.two_factor_corr(0.9, 0.9, 0.5)))

    def test_fwer_control(self):
        for seed in (1, 2):
            rng = np.random.default_rng(seed)
            c = tool.two_factor_corr()
            thr = {"bonf": tool.z_upper(0.05 / 14), "exact": tool.maxz_threshold(c, 0.05, rng, 60000)}
            f = tool.fwer(c, thr, rng, 60000)
            self.assertLess(f["bonf"], 0.05)
            self.assertAlmostEqual(f["exact"], 0.05, delta=0.005)
            self.assertLess(thr["exact"], thr["bonf"])

    def test_identity_maxz_equals_sidak(self):
        rng = np.random.default_rng(3)
        t = tool.maxz_threshold(np.eye(5), 0.05, rng, 200000)
        self.assertAlmostEqual(t, tool.z_upper(tool.sidak_alpha(0.05, 5) / 2), delta=0.02)


if __name__ == "__main__":
    unittest.main()
