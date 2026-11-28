import importlib.util
import math
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("generative_tool_%s" % os.path.basename(_HERE).split("-")[0],
                                               os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestSmoothedBootstrap(unittest.TestCase):
    def test_smoothed_covariance_is_cov_plus_H(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            x = tool.toy_cells(rng, 200, 4)
            S, h = tool.cov0(x), 0.6
            y = tool.smoothed_bootstrap(x, 200000, h, rng)
            rel = np.abs(tool.cov0(y) - (1 + h * h) * S).max() / np.abs(S).max()
            self.assertLess(rel, 0.03)

    def test_corrected_keeps_mean_and_covariance(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            x = tool.toy_cells(rng, 200, 4)
            S = tool.cov0(x)
            y = tool.smoothed_bootstrap(x, 200000, 0.8, rng, corrected=True)
            self.assertLess(np.abs(tool.cov0(y) - S).max() / np.abs(S).max(), 0.03)
            self.assertLess(np.abs(y.mean(0) - x.mean(0)).max(), 0.02)

    def test_kde_logpdf_matches_brute_force(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x, y = tool.toy_cells(rng, 30, 3), rng.normal(size=(7, 3))
            h = 0.4 + 0.2 * seed
            H = h * h * tool.cov0(x)
            Hi, det = np.linalg.inv(H), np.linalg.det(H)
            brute = []
            for yi in y:
                dens = sum(math.exp(-0.5 * (yi - xi) @ Hi @ (yi - xi)) for xi in x)
                brute.append(math.log(dens / (len(x) * math.sqrt((2 * math.pi) ** 3 * det))))
            np.testing.assert_allclose(tool.kde_logpdf(y, x, h), brute, rtol=1e-10, atol=1e-10)

    def test_kde_integrates_to_one_in_1d(self):
        rng = np.random.default_rng(5)
        x = rng.normal(size=(40, 1))
        g = np.linspace(-10, 10, 4001)[:, None]
        mass = np.exp(tool.kde_logpdf(g, x, 0.3)).sum() * (g[1, 0] - g[0, 0])
        self.assertAlmostEqual(float(mass), 1.0, places=6)

    def test_loo_bandwidth_shrinks_with_more_cells(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            hs = [tool.loo_bandwidth(tool.toy_cells(rng, n, 3))[0] for n in (60, 1500)]
            self.assertLess(hs[1], hs[0])

    def test_loo_bandwidth_near_rule_for_gaussian_data(self):
        # for truly Gaussian data the normal-reference rule is near-optimal, so LOO should land close
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x = rng.normal(size=(800, 2)) @ np.array([[1.0, 0.0], [0.6, 0.5]])
            h_loo, _ = tool.loo_bandwidth(x)
            self.assertLess(abs(math.log(h_loo / tool.silverman_h(800, 2))), 0.35)

    def test_only_plain_bootstrap_copies_cells(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x = tool.toy_cells(rng, 100, 5)
            self.assertEqual(tool.duplicate_fraction(tool.plain_bootstrap(x, 500, rng), x), 1.0)
            self.assertEqual(tool.duplicate_fraction(tool.smoothed_bootstrap(x, 500, 0.3, rng), x), 0.0)

    def test_energy_distance_zero_for_identical_and_positive_for_shift(self):
        rng = np.random.default_rng(0)
        a = rng.normal(size=(300, 3))
        self.assertAlmostEqual(tool.energy_distance(a, a), 0.0, places=10)
        self.assertGreater(tool.energy_distance(a, a + 1.0), 10 * tool.energy_distance(a, rng.normal(size=(300, 3))))

    def test_deterministic(self):
        self.assertEqual(tool.run_demo(1), tool.run_demo(1))


if __name__ == "__main__":
    unittest.main()
