import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 4, 7)


class TestDoseScaling(unittest.TestCase):
    def test_noiseless_scaling_exact(self):
        for s in SEEDS:
            w = ds.make_world(s)
            for gene in (0, 5, 17):
                pred, _ = tool.population_scaled(w, gene, 0.0, 5.0)
                np.testing.assert_allclose(pred, ds.ko_delta(w, gene, 5.0), atol=1e-12)

    def test_unscaled_bias_identity(self):
        for s in SEEDS:
            w = ds.make_world(s)
            g = 3
            d1, d2 = ds.ko_delta(w, g, 1.0), ds.ko_delta(w, g, 4.0)
            _, ratio = tool.population_scaled(w, g, 1.0, 4.0)
            mask = np.arange(w.G) != g
            np.testing.assert_allclose((d1 - d2)[:, mask], ((1 - ratio)[:, None] * d1)[:, mask], atol=1e-12)
            np.testing.assert_allclose(d1[:, g], d2[:, g])  # self effect is stage-constant

    def test_ratio_one_changes_nothing(self):
        d = np.random.default_rng(0).normal(size=(4, 6))
        np.testing.assert_allclose(tool.scale_effect(d, np.ones(4), 2), d)

    def test_scaled_wins_when_dose_changes(self):
        for s in SEEDS:
            r = tool.run(s)
            e = r["effect_rmse"]
            self.assertLess(e["scaled_sigmoid_law"], e["unscaled_copy"])
            self.assertLess(e["unscaled_copy"], e["zero"])
            self.assertLess(r["ko_type_mean_rmse"]["scaled_sigmoid_law"], r["ko_type_mean_rmse"]["unscaled_copy"])

    def test_estimated_ratio_close_to_truth(self):
        for s in SEEDS:
            r = tool.run(s)
            # rare types give noisier ratios; compare on the log scale
            np.testing.assert_allclose(np.log(r["estimated_dose_ratio_per_type"]),
                                       np.log(r["true_dose_ratio_per_type"]), atol=0.25)

    def test_deterministic(self):
        self.assertEqual(tool.run(5), tool.run(5))


if __name__ == "__main__":
    unittest.main()
