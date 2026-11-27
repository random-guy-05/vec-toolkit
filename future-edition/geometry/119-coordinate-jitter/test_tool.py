import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestJitter(unittest.TestCase):
    def test_msd_identity_matches_brute_force(self):
        for seed in range(3):
            X = np.random.default_rng(seed).normal(0, 50, (300, 3))
            D = ((X[:, None] - X[None]) ** 2).sum(2)
            brute = D.sum() / (300 * 299)
            self.assertAlmostEqual(tool.mean_sq_pair_distance(X), brute, places=8)

    def test_msd_excess_is_six_sigma_squared(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X = tool.hollow_organ(rng, 3000)
            m0 = tool.mean_sq_pair_distance(X)
            sigma = 10.0
            ex = [tool.mean_sq_pair_distance(tool.jitter(X, sigma, rng)) - m0 for _ in range(200)]
            se = np.std(ex) / np.sqrt(len(ex))
            self.assertLess(abs(np.mean(ex) - 6 * sigma ** 2), 4 * se)

    def test_layer_thickness_and_deconvolution(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            T, s = rng.uniform(10, 40), rng.uniform(2, 10)
            z = rng.uniform(0, T, 200000) + rng.normal(0, s, 200000)
            self.assertAlmostEqual(z.std(), tool.layer_sd(T, s), delta=0.01 * tool.layer_sd(T, s))
            self.assertAlmostEqual(tool.deconvolve_thickness(z.std(), s), T, delta=0.03 * T)
        self.assertTrue(np.isnan(tool.deconvolve_thickness(1.0, 2.0)))

    def test_dice_depends_only_on_sigma_over_voxel(self):
        # scaling coordinates, noise and voxel together leaves Dice unchanged
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X = tool.hollow_organ(rng, 3000)
            e = rng.normal(0, 1, X.shape)
            a = tool.occupancy_dice(X, X + 4.0 * e, 10.0)
            c = 2.0
            b = tool.occupancy_dice(c * X, c * X + c * 4.0 * e, c * 10.0)
            self.assertEqual(a, b)

    def test_metrics_degrade_monotonically_with_sigma(self):
        rng = np.random.default_rng(5)
        truth = tool.hollow_organ(rng, 3000)
        rep = tool.hollow_organ(rng, 3000)
        ret, dice, cav = [], [], []
        for s in (0.0, 4.0, 16.0):
            J = tool.jitter(rep, s, np.random.default_rng(1))
            ret.append(tool.knn_retention(rep, J, 8))
            dice.append(tool.occupancy_dice(truth, J, 30.0))
            cav.append(np.mean(tool.ellipsoidal_radius(J) < 1 - tool.WALL))
        self.assertEqual(ret[0], 1.0)
        self.assertEqual(cav[0], 0.0)
        self.assertTrue(ret[0] > ret[1] > ret[2])
        self.assertTrue(dice[0] > dice[1] > dice[2])
        self.assertTrue(cav[0] < cav[1] < cav[2])

    def test_knn_retention_scale_free(self):
        # retention depends on sigma relative to spacing, not on units
        rng = np.random.default_rng(6)
        X = tool.hollow_organ(rng, 2000)
        e = rng.normal(0, 3.0, X.shape)
        self.assertAlmostEqual(tool.knn_retention(X, X + e), tool.knn_retention(1e-3 * X, 1e-3 * (X + e)), places=12)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        row = out["by_sigma_um"]["16.0"]
        self.assertAlmostEqual(row["msd_excess_um2_mean_of_40_draws"] / row["msd_excess_predicted_6sigma2"], 1.0, delta=0.1)


if __name__ == "__main__":
    unittest.main()
