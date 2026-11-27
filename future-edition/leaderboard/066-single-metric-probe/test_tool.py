import math
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestProbe(unittest.TestCase):
    def test_planted_recovered_exactly(self):
        for seed in (1, 2, 3, 7):
            out = tool.run(seed)
            got = {(p["source"], p["probe"], p["metric"]) for p in out["cross_account_probes"]}
            want = {(d["source"], d["probe"], d["metric"]) for d in out["planted"]}
            self.assertEqual(got, want)
            self.assertEqual(len(out["same_account_single_metric_edits"]), 1)
            self.assertEqual(out["same_account_single_metric_edits"][0]["metric"], "nbhd")

    def test_series_on_de(self):
        out = tool.run(5)
        s = {x["metric"]: x["n_probes"] for x in out["series"]}
        self.assertEqual(s, {"de": 3, "mmd": 1})

    def test_clean_board_has_no_probes(self):
        for seed in (8, 9, 10):
            acct, times, vals, _ = tool.make_board(seed, plant=False)
            self.assertEqual(tool.find_probes(acct, times, vals, min_bits=0.0), [])

    def test_bits_only_from_continuous(self):
        vals = np.array([[1, 2, 3, 4, 100, 6, 7], [9, 2, 3, 4, 100, 6, 7], [5, 8, 8, 8, 90, 8, 8.]])
        self.assertAlmostEqual(tool.tie_bits(vals, 0, 1), 5 * math.log2(3 / 2))

    def test_full_copy_not_reported(self):
        vals = np.array([[1, 2, 3, 4, 100, 6, 7.], [1, 2, 3, 4, 100, 6, 7.]])
        self.assertEqual(tool.find_probes(["a", "b"], np.array([0., 1.]), vals, 0.0), [])


if __name__ == "__main__":
    unittest.main()
