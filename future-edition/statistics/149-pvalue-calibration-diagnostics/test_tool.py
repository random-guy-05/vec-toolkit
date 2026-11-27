import importlib.util
import math
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_149", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestCalibration(unittest.TestCase):
    def test_norm_ppf_inverts_cdf(self):
        q = np.array([1e-12, 1e-6, 0.001, 0.02, 0.3, 0.5, 0.8, 0.99, 1 - 1e-9])
        x = tool.norm_ppf(q)
        back = np.array([0.5 * math.erfc(-v / math.sqrt(2)) for v in x])
        self.assertTrue(np.allclose(back, q, rtol=1e-7, atol=1e-15))
        self.assertAlmostEqual(float(tool.norm_ppf(np.array([0.975]))[0]), 1.959963985, places=7)

    def test_kolmogorov_reference(self):
        self.assertAlmostEqual(tool.kolmogorov_sf(1.3581), 0.05, places=3)

    def test_verdicts_across_seeds(self):
        for seed in range(4):
            g = tool.generators(np.random.default_rng(seed))
            r = {k: tool.calibration_report(v) for k, v in g.items()}
            self.assertAlmostEqual(r["calibrated_null"]["lambda_gc"], 1.0, delta=0.08)
            self.assertGreater(r["calibrated_null"]["ks_p"], 1e-4)
            self.assertEqual(r["inflated_sd_1.4"]["verdict"], "inflated")
            self.assertEqual(r["deflated_sd_0.7"]["verdict"], "deflated")
            self.assertGreater(r["null_plus_5pct_signal"]["observed_over_expected_tail"]["0.001"], 10)
            self.assertLess(r["null_plus_5pct_signal"]["lambda_gc"], 1.25)


if __name__ == "__main__":
    unittest.main()
