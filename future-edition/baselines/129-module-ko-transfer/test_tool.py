import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 4, 7)


class TestModuleKOTransfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = {s: tool.run(s) for s in SEEDS}

    def test_same_module_copy_beats_zero_off_self(self):
        for s, r in self.runs.items():
            e = r["same_module"]["effect_rmse_excluding_A_B"]
            self.assertLess(e["copy_training"], e["zero"], s)

    def test_different_module_copy_hurts(self):
        for s, r in self.runs.items():
            e = r["different_module"]["effect_rmse_all_genes"]
            self.assertGreater(e["copy_training"], e["zero"], s)

    def test_module_aware_best_on_average(self):
        for case in ("same_module", "different_module"):
            for metric in ("effect_rmse_all_genes", "effect_rmse_excluding_A_B"):
                avg = {k: np.mean([r[case][metric][k] for r in self.runs.values()])
                       for k in ("zero", "copy_training", "module_aware")}
                self.assertLessEqual(avg["module_aware"], min(avg["zero"], avg["copy_training"]), (case, metric))

    def test_self_effect_moves_to_new_gene(self):
        for s, r in self.runs.items():
            for case in ("same_module", "different_module"):
                self.assertAlmostEqual(r[case]["predicted_self_effect"], r[case]["true_self_effect"], delta=0.2)

    def test_noiseless_same_dose_is_exact(self):
        # with the true effect of A, exact loadings and equal doses, the prediction is exact
        w = ds.make_world(11)
        A, Bs, Bd = tool.pick_genes(w)
        w.a[:, Bd] = w.a[:, A]; w.b[:, Bd] = w.b[:, A]; w.c[:, Bd] = w.c[:, A]
        rng = np.random.default_rng(0)
        P = tool.specimen_pseudobulks(w, 2.0, 400, rng, noise_sd=0.0)
        pred, _, _ = tool.module_aware_predict(ds.ko_delta(w, A, 2.0), A, Bd, P)
        np.testing.assert_allclose(pred, ds.ko_delta(w, Bd, 2.0), atol=0.05)

    def test_more_specimens_better_membership(self):
        for r in self.runs.values():
            sens = r["specimen_count_sensitivity"]
            self.assertLessEqual(sens["n_spec=4"]["membership_accuracy"], sens["n_spec=24"]["membership_accuracy"])

    def test_deterministic(self):
        self.assertEqual(tool.run(5), tool.run(5))


if __name__ == "__main__":
    unittest.main()
