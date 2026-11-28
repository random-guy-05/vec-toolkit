import unittest

import numpy as np

import tool


class DoseDurationTests(unittest.TestCase):
    def test_exact_constant_input_and_washout(self):
        for seed in range(3):
            gain = np.random.default_rng(seed).uniform(0.5, 3)
            x = np.r_[np.full(30, gain), np.zeros(30)]
            out = tool.receptor_response(x, 0.1, 1.3, 1.0)
            t = 0.1 * np.arange(31)
            expected = gain / (1 + gain) * (1 - np.exp(-t / 1.3))
            np.testing.assert_allclose(out[:31], expected, atol=1e-12)
            np.testing.assert_allclose(out[30:], expected[-1] * np.exp(-t / 1.3), atol=1e-12)

    def test_equal_dose_can_have_different_duration(self):
        report = tool.run_demo(7)["pulses"]
        self.assertEqual(report["brief_high"]["dose"], report["sustained_low"]["dose"])
        self.assertGreater(report["sustained_low"]["time_above_threshold"],
                           report["brief_high"]["time_above_threshold"])
