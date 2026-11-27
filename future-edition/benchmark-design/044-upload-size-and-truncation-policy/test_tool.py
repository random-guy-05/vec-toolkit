import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("bd044_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestUploadSize(unittest.TestCase):
    def setUp(self):
        self.runs = [tool.run_demo(s, sizes=(250, 1000), reps=6) for s in range(3)]

    def test_biased_rewards_bigger_uploads(self):
        for r in self.runs:
            t = r["mean_score_by_upload_size"]
            gap_b = t["250"]["biased_all_rows"] - t["1000"]["biased_all_rows"]
            gap_u = t["250"]["unbiased_all_rows"] - t["1000"]["unbiased_all_rows"]
            gap_f = t["250"]["fixed_m_biased"] - t["1000"]["fixed_m_biased"]
            self.assertGreater(gap_b, 0)
            self.assertLess(abs(gap_u), 0.3 * gap_b)
            self.assertLess(abs(gap_f), 0.3 * gap_b)

    def test_head_truncation_drops_last_type(self):
        for r in self.runs:
            t = r["truncation_demo"]
            self.assertEqual(t["type_fractions_head_truncated"][2], 0.0)
            self.assertGreater(t["type_fractions_random_subsample"][2], 0.1)
            self.assertGreater(t["mmd2_head_truncated"], t["mmd2_random_subsample"])

    def test_biased_bias_closed_form(self):
        # identical distributions: E[biased] - E[unbiased] ~= (1-E k)/n + (1-E k)/m > 0
        rng = np.random.default_rng(0)
        x = rng.normal(size=(200, 3)); y = rng.normal(size=(200, 3))
        self.assertGreater(tool.mmd2(x, y, 1.0), tool.mmd2(x, y, 1.0, unbiased=True))

    def test_fixed_m_rejects_small(self):
        rng = np.random.default_rng(0)
        with self.assertRaises(ValueError):
            tool.fixed_m_score(np.zeros((10, 2)), np.zeros((10, 2)), 1.0, 20, rng)


if __name__ == "__main__":
    unittest.main()
