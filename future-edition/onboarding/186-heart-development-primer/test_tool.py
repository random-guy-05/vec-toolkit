import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestHeart(unittest.TestCase):
    def test_fhf_matches_closed_form(self):
        rows = tool.simulate()
        for t, row in enumerate(rows):
            self.assertAlmostEqual(row["cm_from_fhf"], tool.fhf_closed_form(t), places=8)

    def test_shf_share_rises_and_cm_monotone(self):
        rows = tool.simulate()
        cm = [r["cm_from_fhf"] + r["cm_from_shf"] for r in rows]
        self.assertTrue(all(b >= a for a, b in zip(cm, cm[1:])))
        share = [r["cm_from_shf"] / c for r, c in zip(rows, cm) if c > 0]
        self.assertTrue(all(b >= a - 1e-12 for a, b in zip(share, share[1:])))
        self.assertGreater(share[-1], 0.5)

    def test_shf_silent_before_start(self):
        for r in tool.simulate():
            if r["day"] <= tool.PARAMS["shf_start_day"]:
                self.assertEqual(r["cm_from_shf"], 0.0)

    def test_sampling_matches_expectation(self):
        rows = tool.simulate()
        last = rows[-1]
        tot = sum(last[k] for k in ("fhf_prog", "shf_prog", "cm_from_fhf", "cm_from_shf"))
        for s in range(5):
            c = tool.sample_cells(np.random.default_rng(s), last, n=20000)
            self.assertLess(abs(c["cm_from_shf"] / 20000 - last["cm_from_shf"] / tot), 0.015)

    def test_parameter_change_moves_share(self):
        p = dict(tool.PARAMS); p["shf_growth"] = 0.05
        lo = tool.simulate(p)[-1]
        hi = tool.simulate()[-1]
        f = lambda r: r["cm_from_shf"] / (r["cm_from_shf"] + r["cm_from_fhf"])
        self.assertLess(f(lo), f(hi))


if __name__ == "__main__":
    unittest.main()
