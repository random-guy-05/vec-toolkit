import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 3, 7)


class TestOTMidpoint(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = {s: tool.run(s) for s in SEEDS}

    def test_translation_gives_identity_and_exact_midpoint(self):
        # for squared cost, Y = X + v is matched by the identity, so the midpoint is X + v/2
        for s in SEEDS:
            rng = np.random.default_rng(s)
            X = rng.normal(size=(60, 5)); v = rng.normal(size=5) * 3
            mid, sig = tool.exact_midpoint(X, X + v)
            np.testing.assert_array_equal(sig, np.arange(60))
            np.testing.assert_allclose(mid, X + v / 2, atol=1e-12)

    def test_sinkhorn_marginals_and_limits(self):
        rng = np.random.default_rng(0)
        X = rng.normal(size=(50, 4)); Y = rng.normal(size=(40, 4)) + 1
        C = ds.sqdist(X, Y)
        P = tool.sinkhorn_plan(C, 0.05 * np.median(C))
        np.testing.assert_allclose(P.sum(0), 1 / 40, atol=1e-12)
        np.testing.assert_allclose(P.sum(1), 1 / 50, atol=1e-4)
        # eps -> infinity: plan -> product of marginals, barycentric map -> mean of Y
        Pbig = tool.sinkhorn_plan(C, 1e6 * np.median(C), n_iter=50)
        np.testing.assert_allclose(tool.barycentric_map(Pbig, Y), np.tile(Y.mean(0), (50, 1)), atol=1e-4)
        # small eps: transport cost approaches the exact assignment cost (equal sizes)
        Ys = Y[:50] if len(Y) >= 50 else np.concatenate([Y, Y[:10]])
        Cs = ds.sqdist(X, Ys)
        exact = Cs[np.arange(50), ds.lap(Cs)].mean()
        Ps = tool.sinkhorn_plan(Cs, 0.002 * np.median(Cs), n_iter=2000)
        self.assertLess((Ps * Cs).sum() - exact, 0.02 * exact)

    def test_exact_midpoint_preserves_mean(self):
        for s in SEEDS:
            for sc in self.runs[s]["scenarios"]:
                self.assertLess(sc["midpoint_mean_error_max"], 1e-10)

    def test_balanced_plan_forces_cross_type_matches(self):
        # any coupling of the two label histograms moves at least their total-variation distance
        for s in SEEDS:
            for sc in self.runs[s]["scenarios"]:
                self.assertGreaterEqual(sc["exact_ot_cross_type_fraction"] + 1e-12,
                                        sc["min_possible_cross_type_fraction"])
                self.assertGreater(sc["min_possible_cross_type_fraction"], 0.05)

    def test_spread_shrinkage_ordering(self):
        for s in SEEDS:
            for sc in self.runs[s]["scenarios"]:
                m = sc["methods"]
                sp = [m["sinkhorn_midpoint_eps%g" % e]["spread_ratio"] for e in (0.01, 0.1, 1.0)]
                self.assertTrue(sp[0] > sp[1] > sp[2])
                self.assertLess(sp[2], 0.5)
                self.assertLess(m["random_pair_midpoint"]["spread_ratio"], m["exact_ot_midpoint"]["spread_ratio"])
                self.assertLess(m["exact_ot_midpoint"]["spread_ratio"], 0.95)
                self.assertLess(abs(m["typewise_midpoint_spread_restored"]["spread_ratio"] - 1),
                                abs(m["exact_ot_midpoint"]["spread_ratio"] - 1))

    def test_large_drift_mixture_fails_and_ot_helps(self):
        for s in SEEDS:
            small, large = self.runs[s]["scenarios"]
            self.assertGreater(large["drift_to_spread_ratio"], 2 * small["drift_to_spread_ratio"])
            m = large["methods"]
            self.assertLess(m["exact_ot_midpoint"]["energy"], m["mixture_of_brackets"]["energy"])
            self.assertLess(m["typewise_midpoint_spread_restored"]["energy"], m["exact_ot_midpoint"]["energy"])
            self.assertLess(m["typewise_midpoint_spread_restored"]["energy"], 0.25 * m["mixture_of_brackets"]["energy"])
            # with small drift the mixture is a reasonable baseline
            ms = small["methods"]
            self.assertLess(ms["mixture_of_brackets"]["energy"], 3 * ms["oracle_resample"]["energy"] + 0.05)

    def test_all_full_midpoints_share_pseudobulk(self):
        # mixture and any balanced midpoint have the same mean (average of the bracket means)
        for s in SEEDS:
            for sc in self.runs[s]["scenarios"]:
                m = sc["methods"]
                for k in ("random_pair_midpoint", "exact_ot_midpoint", "sinkhorn_midpoint_eps0.01"):
                    self.assertAlmostEqual(m[k]["pseudobulk_rmse"], m["mixture_of_brackets"]["pseudobulk_rmse"], places=3)

    def test_recolour_hits_target_covariance(self):
        rng = np.random.default_rng(2)
        Z = rng.normal(size=(200, 6)) @ rng.normal(size=(6, 6))
        A = rng.normal(size=(6, 6)); S = A @ A.T + np.eye(6)
        R = tool.recolour(Z, S)
        np.testing.assert_allclose(np.cov(R.T), S, atol=1e-8)
        np.testing.assert_allclose(R.mean(0), Z.mean(0), atol=1e-10)

    def test_deterministic(self):
        self.assertEqual(tool.run(7), self.runs[7])


if __name__ == "__main__":
    unittest.main()
