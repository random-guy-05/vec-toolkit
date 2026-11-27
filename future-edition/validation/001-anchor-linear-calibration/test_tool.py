import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestAnchorCalibration(unittest.TestCase):
    def test_press_equals_explicit_loo(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            x = rng.uniform(0, 10, 9)
            y = 3 + 2 * x + rng.normal(0, 1, 9)
            np.testing.assert_allclose(tool.press_residuals(x, y), y - tool.loo_predictions(x, y), atol=1e-9)

    def test_noise_free_is_exact(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            y = rng.uniform(50, 90, 6)
            x = 7 + 0.4 * y
            cal = tool.calibrate(x, y)
            self.assertLess(cal["loo_mae"], 1e-8)
            self.assertAlmostEqual(cal["slope"], 1 / 0.4, places=8)

    def test_calibration_beats_raw_proxy(self):
        for seed in range(6):
            res = tool.simulate(seed)
            for m in res.values():
                self.assertLess(m["loo_mae"], m["raw_mae"])

    def test_loo_exceeds_in_sample(self):
        for seed in range(6):
            for m in tool.simulate(seed).values():
                self.assertGreaterEqual(m["loo_mae"] + 1e-12, m["in_sample_mae"])

    def test_cli_runs(self):
        import contextlib, io, json
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            tool.main(["--seed", "3"])
        self.assertIn("metrics", json.loads(buf.getvalue()))


if __name__ == "__main__":
    unittest.main()
