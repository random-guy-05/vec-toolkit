import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestStaging(unittest.TestCase):
    def test_closed_form_matches_monte_carlo(self):
        for s in range(5):
            r = tool.run(s)["P_E8.25_younger_than_E8.0"]
            self.assertLess(abs(r["monte_carlo"] - r["closed_form"]), 0.03)

    def test_somite_clock_beats_label(self):
        for s in range(5):
            r = tool.run(s)["staging_rmse_days"]
            self.assertLess(r["somite_clock"], r["nominal_label"])

    def test_clock_inversion_and_onset(self):
        p = tool.DEFAULTS
        self.assertTrue(np.isnan(tool.age_from_somites([0])[0]))
        self.assertAlmostEqual(float(tool.age_from_somites([12])[0]), p["somite_onset_day"] + 1.0)
        rng = np.random.default_rng(0)
        self.assertTrue(np.all(tool.somites_from_age(rng, np.full(100, 7.0)) == 0))

    def test_out_of_order_properties(self):
        self.assertAlmostEqual(tool.p_out_of_order(0.0), 0.5)
        vals = [tool.p_out_of_order(d) for d in (0.1, 0.25, 0.5, 1.0)]
        self.assertTrue(all(x > y for x, y in zip(vals, vals[1:])))

    def test_deterministic(self):
        self.assertEqual(tool.run(2), tool.run(2))


if __name__ == "__main__":
    unittest.main()
