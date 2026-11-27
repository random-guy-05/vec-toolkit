import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestAnalog(unittest.TestCase):
    def test_shared_assumption_most_flattered(self):
        for seed in range(5):
            bias, n = tool.analog_bias(tool.Atlas(np.random.default_rng(seed)))
            self.assertGreater(n, 5)
            self.assertEqual(min(bias, key=bias.get), "linear")
            self.assertLess(bias["linear"], 0)

    def test_correction_improves_error_prediction(self):
        for seed in range(3):
            r = tool.simulate(seed, reps=25)
            self.assertLess(r["mae_corrected_vs_real_error"], r["mae_raw_vs_real_error"])
            self.assertGreaterEqual(r["corrected_picks_real_best"], r["raw_proxy_picks_real_best"])

    def test_target_hidden_from_participant_data(self):
        a = tool.Atlas(np.random.default_rng(0))
        self.assertNotIn(a.target, a.A)
        self.assertNotIn(a.target, a.B)

    def test_no_bias_without_assumption_noise_free(self):
        # if the generating curve is linear in time and noise is 0, proxy = truth -> zero bias
        a = tool.Atlas(np.random.default_rng(1), noise=0.0)
        a.amp[:] = 0.0
        a.A = {s: a.truth(s) + 0.1 * s for s in a.A}
        a.B = {s: a.truth(s) + 0.1 * s for s in a.B}
        bias, _ = tool.analog_bias(a)
        for v in bias.values():
            self.assertAlmostEqual(v, 0.0, places=10)


if __name__ == "__main__":
    unittest.main()
