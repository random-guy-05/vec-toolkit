import unittest

import numpy as np

import tool


class CollinearityTests(unittest.TestCase):
    def test_speed_schedule_is_invertible_and_sets_boundary_positions(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            speeds = rng.uniform(1.5, 5.5, 3)
            position, time = tool.make_speed_schedule([0, 3, 8], speeds)
            t = np.linspace(0, 14, 40)
            np.testing.assert_allclose(time(position(t)), t, atol=1e-12)
            axis = np.linspace(0, float(position(13)), 2400)
            on, _ = tool.lay_down_axis(rng, time, 5, 2, 0, axis, 2)
            observed = tool.boundary_positions(axis, on.mean(axis=1))
            np.testing.assert_allclose(observed, position(2 * np.arange(1, 6)), atol=axis[1])
            identity = tool.identity_posterior_prevalence(on[:, 0])
            self.assertTrue(np.all(np.diff(identity) >= 0))

    def test_noisy_onset_fraction_matches_gaussian_prediction(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            _, time = tool.make_speed_schedule([0], [3])
            axis = np.linspace(8, 16, 30)
            on, exit_time = tool.lay_down_axis(rng, time, 2, 2, 0.55, axis, 3000)
            predicted = tool.norm_cdf((exit_time - 4) / 0.55)
            np.testing.assert_allclose(on[:, :, 1].mean(axis=1), predicted, atol=0.033)
