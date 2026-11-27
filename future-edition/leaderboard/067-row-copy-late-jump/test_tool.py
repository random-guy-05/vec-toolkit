import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestCopies(unittest.TestCase):
    def test_planted_classification(self):
        for seed in (1, 2, 3, 4, 7):
            out = tool.run(seed)
            kinds = {(c["copy_account"], c["kind"]) for c in out["cross_account"]}
            self.assertEqual(kinds, {("Jumper-sim", "late jump"), ("Twin-b", "co-submission")})
            self.assertEqual(len(out["self_duplicates"]), 1)

    def test_origin_is_earlier(self):
        for seed in (5, 6):
            for c in tool.run(seed)["cross_account"]:
                self.assertGreaterEqual(c["lag_days"], 0)

    def test_clean_board_no_copies(self):
        for seed in (8, 9):
            acct, times, vals = tool.make_board(seed, plant=False)
            cross, self_dup = tool.find_copies(acct, times, vals)
            self.assertEqual(cross, [])
            self.assertEqual(self_dup, [])

    def test_robust_z(self):
        self.assertAlmostEqual(tool.robust_z(5.0, [1.0, 1.0, 1.0]), 16.0)
        self.assertGreater(tool.robust_z(10.0, [0.5, 1.0, 1.5, 0.8]), 3)

    def test_copy_not_late_when_early(self):
        acct = ["a", "a", "b", "b", "b"]
        times = np.array([0.0, 10.0, 20.0, 5000.0, 6000.0])
        vals = np.array([[60.0] * 7, [70.0] * 7, [50.0] * 7, [51.0] * 7, [70.0] * 7])
        cross, _ = tool.find_copies(acct, times, vals, late_frac=0.99)
        self.assertEqual(cross[0]["kind"], "late jump")
        cross, _ = tool.find_copies(acct, times, vals, late_frac=1.01)
        self.assertEqual(cross[0]["kind"], "cross-account copy")


if __name__ == "__main__":
    unittest.main()
