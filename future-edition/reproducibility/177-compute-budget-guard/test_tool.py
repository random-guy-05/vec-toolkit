import importlib.util
import math
import pathlib
import sys
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_177", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_177"] = tool
_s.loader.exec_module(tool)


class TestBudget(unittest.TestCase):
    def test_constant_cost_closed_form(self):
        # with constant cost c (after the prior phase), iteration n+1 starts iff
        # setup + n*c + safety*c + save <= B
        for c, B in ((10.0, 1000.0), (7.0, 500.0), (33.0, 2000.0)):
            costs = np.full(1000, c)
            r = tool.simulate("predictive", costs, B, 50.0, 20.0)
            n = 0
            while 50.0 + n * c + 1.2 * (2 * c if n < 3 else c) + 20.0 <= B:
                n += 1
            self.assertEqual(r["iterations_done"], n)
            self.assertTrue(r["finished_in_time"])

    def test_ledger_sums_to_elapsed_and_policies_compare(self):
        wins = 0
        for seed in range(8):
            d = tool.demo(seed)
            for pol in d["policies"].values():
                self.assertAlmostEqual(sum(pol["ledger"].values()), pol["elapsed_s"], places=6)
            pa, pp = d["policies"]["check_after"], d["policies"]["predictive"]
            self.assertTrue(pp["finished_in_time"], seed)
            self.assertGreaterEqual(pa["iterations_done"], pp["iterations_done"])
            wins += (not pa["finished_in_time"])
        self.assertGreater(wins, 0)

    def test_eta_linear(self):
        clk = tool.FakeClock(); b = tool.Budget(100.0, clock=clk)
        clk.advance(30.0)
        self.assertAlmostEqual(b.eta(3, 10), 70.0)
        self.assertIsNone(b.eta(0, 10))


if __name__ == "__main__":
    unittest.main()
