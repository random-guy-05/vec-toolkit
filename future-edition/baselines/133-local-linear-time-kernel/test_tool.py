import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 7)
TS = np.arange(6.0)


class TestLocalLinearKernel(unittest.TestCase):
    def test_weight_identities(self):
        for t_star, bws in ((-1.0, (0.5, 1.0, 3.0, 1e6)), (2.5, (0.5, 1.0, 3.0, 1e6)),
                            (7.0, (0.5, 1.0, 3.0, 1e6)), (10.0, (2.0, 1e6))):
            for bw in bws:
                nw = tool.nw_weights(TS, t_star, bw); ll = tool.ll_weights(TS, t_star, bw)
                self.assertAlmostEqual(nw.sum(), 1.0, places=12)
                self.assertTrue((nw >= 0).all())
                self.assertAlmostEqual(ll.sum(), 1.0, places=9)
                self.assertAlmostEqual(ll @ TS, t_star, places=8)

    def test_local_linear_exact_for_linear_truth(self):
        for s in SEEDS:
            w = ds.make_world(s)
            M = np.array([ds.type_means(w, t) for t in TS])
            for t_star, bws in ((2.5, (0.5, 2.0, 1e6)), (4.6, (0.5, 2.0, 1e6)), (7.0, (0.5, 2.0, 1e6)), (10.0, (2.0, 1e6))):
                for bw in bws:
                    pred = tool.smooth(M, tool.ll_weights(TS, t_star, bw))
                    np.testing.assert_allclose(pred, ds.type_means(w, t_star), atol=1e-8)

    def test_nw_bias_closed_form(self):
        for s in SEEDS:
            w = ds.make_world(s)
            M = np.array([ds.type_means(w, t) for t in TS])
            for t_star in (4.6, 7.0):
                for bw in (0.5, 2.0):
                    pred = tool.smooth(M, tool.nw_weights(TS, t_star, bw))
                    np.testing.assert_allclose(pred - ds.type_means(w, t_star),
                                               tool.nw_linear_bias(w, TS, t_star, bw), atol=1e-10)

    def test_ll_quadratic_bias_closed_form(self):
        for s in SEEDS:
            w = ds.make_world(s, curvature=0.05)
            M = np.array([ds.type_means(w, t) for t in TS])
            for t_star in (2.5, 7.0):
                for bw in (0.7, 3.0):
                    pred = tool.smooth(M, tool.ll_weights(TS, t_star, bw))
                    np.testing.assert_allclose(pred - ds.type_means(w, t_star),
                                               tool.ll_quadratic_bias(w, TS, t_star, bw), atol=1e-9)

    def test_nw_narrow_kernel_extrapolation_is_copy_last(self):
        nw = tool.nw_weights(TS, 7.0, 0.3)
        self.assertGreater(nw[-1], 0.999)

    def test_measured_behaviour(self):
        for s in SEEDS:
            r = tool.run(s)["scenarios"]
            lin = r["linear_drift"]["t*=7.0"]
            # LL beats NW in extrapolation at every bandwidth >= 2 on a linear drift
            for bw in ("bw=2.0", "bw=4.0", "global"):
                self.assertLess(lin[bw]["ll_rmse"], lin[bw]["nw_rmse"])
            # LL extrapolation pays variance: sum of squared weights falls as bandwidth grows
            ssq = [lin[b]["ll_sum_sq_weights"] for b in ("bw=0.5", "bw=1.0", "bw=2.0", "bw=4.0")]
            self.assertTrue(all(x >= y for x, y in zip(ssq, ssq[1:])))
            self.assertLess(lin["bw=0.5"]["ll_min_weight"], 0)
            # curvature: LL bias grows with bandwidth in extrapolation
            cur = r["curved_drift"]["t*=7.0"]
            b = [cur[x]["ll_bias_closed_form"] for x in ("bw=0.5", "bw=1.0", "bw=2.0", "bw=4.0", "global")]
            self.assertTrue(all(x <= y for x, y in zip(b, b[1:])))
            # symmetric centre target: NW and LL coincide
            c = r["linear_drift"]["t*=2.5"]["global"]
            self.assertAlmostEqual(c["nw_rmse"], c["ll_rmse"], places=6)

    def test_deterministic(self):
        self.assertEqual(tool.run(5), tool.run(5))


if __name__ == "__main__":
    unittest.main()
