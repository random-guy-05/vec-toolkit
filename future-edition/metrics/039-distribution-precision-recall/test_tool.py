import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestPR(unittest.TestCase):
    def test_identity_and_swap(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            x, y = rng.normal(size=(150, 4)), rng.normal(size=(120, 4)) * 1.5
            pr = tool.precision_recall(x, x)
            self.assertEqual(pr, {"precision": 1.0, "recall": 1.0})
            a, b = tool.precision_recall(x, y), tool.precision_recall(y, x)
            self.assertEqual(a["precision"], b["recall"])
            self.assertEqual(a["recall"], b["precision"])

    def test_failure_modes_separate(self):
        for seed in range(4):
            r = tool.run(seed)["results"]
            mc, od, rep = r["mode_collapse_3_of_6_types"], r["overdispersed_sd_x2"], r["replicate"]
            self.assertGreater(mc["precision"], 0.9)
            self.assertAlmostEqual(mc["recall"], 0.5, delta=0.1)
            self.assertLess(od["precision"], 0.6)
            self.assertGreater(od["recall"], 0.9)
            self.assertGreater(rep["precision"], 0.9)
            self.assertGreater(rep["recall"], 0.9)


if __name__ == "__main__":
    unittest.main()
