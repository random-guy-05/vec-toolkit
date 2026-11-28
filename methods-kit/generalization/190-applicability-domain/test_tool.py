import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _setup(seed, n=800, d=6):
    rng = np.random.default_rng(seed)
    return rng, tool.make_correlated(rng, n, d), tool.ApplicabilityDomain()


class TestApplicabilityDomain(unittest.TestCase):
    def test_false_flag_rate_on_fresh_data_is_small(self):
        rates = []
        for seed in range(8):
            rng, X, ad = _setup(seed)
            ad.fit(X)
            rates.append(ad.flags(tool.make_correlated(rng, 3000, 6))["knn"].mean())
        self.assertAlmostEqual(np.mean(rates), 0.05, delta=0.025)

    def test_leverage_of_training_cells_sums_to_p_plus_1(self):
        _, X, ad = _setup(1)
        ad.fit(X)
        self.assertAlmostEqual(ad.leverage(X).sum(), X.shape[1] + 1, places=6)
        self.assertAlmostEqual(ad.lev_threshold, 3 * 7 / 800)

    def test_wider_population_is_flagged(self):
        for seed in range(5):
            rng, X, ad = _setup(seed)
            ad.fit(X)
            f = ad.flags(tool.make_correlated(rng, 1000, 6) * 3.0)
            self.assertGreater(f["knn"].mean(), 0.9)
            self.assertGreater(f["leverage"].mean(), 0.7)

    def test_off_manifold_cells_pass_range_check_but_fail_knn(self):
        for seed in range(5):
            rng, X, ad = _setup(seed)
            ad.fit(X)
            # flip every second gene: inside every range, against the training correlation
            Z = tool.make_correlated(rng, 1000, 6)
            Z[:, 1::2] *= -1
            Z = np.clip(Z, ad.lo + 1e-6, ad.hi - 1e-6)
            f = ad.flags(Z)
            self.assertLess(f["range"].mean(), 0.05)
            self.assertGreater(f["knn"].mean(), 0.6)
            self.assertGreater(f["leverage"].mean(), 0.5)

    def test_error_is_larger_outside_the_domain(self):
        ratio = []
        for seed in range(6):
            rng, X, ad = _setup(seed)
            y = tool.true_fn(X) + rng.normal(0, 0.1, len(X))
            w = np.linalg.lstsq(tool.quad_features(X), y, rcond=None)[0]
            ad.fit(X)
            Xn = tool.make_correlated(rng, 3000, 6) * 3.0
            e = np.abs(tool.quad_features(Xn) @ w - tool.true_fn(Xn))
            f = ad.flags(Xn)["knn"]
            ratio.append(np.median(e[f]) / np.median(e[~f]))
        self.assertGreater(np.mean(ratio), 2.0)

    def test_k_nearest_distance_matches_brute_force(self):
        rng, X, ad = _setup(3, n=60, d=3)
        ad.fit(X)
        Xn = rng.normal(size=(5, 3))
        Z, Zn = (X - ad.mu) / ad.sd, (Xn - ad.mu) / ad.sd
        ref = [np.sort(np.linalg.norm(Z - z, axis=1))[:5].mean() for z in Zn]
        self.assertTrue(np.allclose(ad.knn_distance(Xn), ref))


if __name__ == "__main__":
    unittest.main()
