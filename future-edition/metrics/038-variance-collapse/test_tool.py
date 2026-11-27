import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestCollapse(unittest.TestCase):
    def test_matched_mse_closed_form(self):
        for seed in range(4):
            out = tool.run(seed)
            for k, e in out["expected_matched_mse"].items():
                self.assertAlmostEqual(out["results"][k]["matched_mse"], e, delta=0.05 * e)

    def test_distribution_metrics_reverse_the_order(self):
        for seed in range(4):
            r = tool.run(seed)["results"]
            s, h, c = r["sampled_cells"], r["shrunk_halfway"], r["centroid_per_cell"]
            self.assertLess(c["matched_mse"], h["matched_mse"])
            self.assertLess(h["matched_mse"], s["matched_mse"])
            self.assertGreater(c["mmd2_median"], h["mmd2_median"])
            self.assertGreater(h["mmd2_median"], s["mmd2_median"])
            self.assertGreater(c["energy"], h["energy"])
            self.assertGreater(h["energy"], s["energy"])
            for v in r.values():
                self.assertLess(v["pseudobulk_mse"], 0.01)


if __name__ == "__main__":
    unittest.main()
