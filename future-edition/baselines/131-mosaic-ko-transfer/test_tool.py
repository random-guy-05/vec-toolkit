import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 4, 7)


class TestMosaicKOTransfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = {s: tool.run(s) for s in SEEDS}

    def test_rho_recovered(self):
        for s, r in self.runs.items():
            self.assertAlmostEqual(r["mosaic"]["rho_hat"], 0.6, delta=0.05, msg=s)
            self.assertGreater(r["complete_ko_rho_1"]["rho_hat"], 0.98)

    def test_rho_recovered_for_other_fractions(self):
        for rho in (0.2, 0.45, 0.85):
            for s in (1, 2):
                rng = np.random.default_rng(s)
                w = ds.make_world(s)
                g = int(np.argmax(w.a.mean(0)))
                ctrl = ds.sample_cells(w, 2.0, 1500, rng)
                L, X, _ = tool.mosaic_ko(w, 2.0, 1500, rng, g, rho)
                rho_hat, _, _ = tool.estimate_mosaic(ctrl, (L, X), g, w.K)
                self.assertAlmostEqual(rho_hat, rho, delta=0.05)

    def test_same_mean_both_transfers(self):
        # the mean-shift effect equals rho_hat * full effect up to sampling noise
        rng = np.random.default_rng(3)
        w = ds.make_world(3)
        g = int(np.argmax(w.a.mean(0)))
        ctrl = ds.sample_cells(w, 2.0, 3000, rng)
        L, X, _ = tool.mosaic_ko(w, 2.0, 3000, rng, g, 0.5)
        rho_hat, _, d_full = tool.estimate_mosaic(ctrl, (L, X), g, w.K)
        d_mean = tool.mean_shift_effect(ctrl, (L, X), w.K)
        main = int(np.argmax(np.bincount(L)))
        np.testing.assert_allclose(d_mean[main], rho_hat * d_full[main], atol=0.08)
        for s, r in self.runs.items():
            p = r["mosaic"]["predictions"]
            self.assertLess(abs(p["mean_shift"]["pseudobulk_rmse"] - p["mixture"]["pseudobulk_rmse"]), 0.03)
            self.assertLess(p["mean_shift"]["pseudobulk_rmse"], 0.3 * p["no_effect"]["pseudobulk_rmse"])

    def test_mixture_wins_distribution(self):
        for s, r in self.runs.items():
            p = r["mosaic"]["predictions"]
            self.assertLess(p["mixture"]["energy_affected_genes"], p["mean_shift"]["energy_affected_genes"], s)
            self.assertGreater(p["mean_shift"]["halfway_cell_fraction"],
                               r["mosaic"]["truth_halfway_cell_fraction"] + 0.3)
            self.assertLess(abs(p["mixture"]["halfway_cell_fraction"]
                                - r["mosaic"]["truth_halfway_cell_fraction"]), 0.1)

    def test_rho_one_makes_them_equivalent(self):
        for s, r in self.runs.items():
            p = r["complete_ko_rho_1"]["predictions"]
            self.assertLess(abs(p["mixture"]["energy_affected_genes"] - p["mean_shift"]["energy_affected_genes"]), 0.03)
            self.assertLess(abs(p["mixture"]["halfway_cell_fraction"] - p["mean_shift"]["halfway_cell_fraction"]), 0.02)

    def test_deterministic(self):
        self.assertEqual(tool.run(5), tool.run(5))


if __name__ == "__main__":
    unittest.main()
