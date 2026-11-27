import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 7)


class TestTypewiseKOTransfer(unittest.TestCase):
    def test_logodds_always_valid_composition(self):
        rng = np.random.default_rng(0)
        for _ in range(50):
            p = rng.dirichlet(np.ones(5))
            q = tool.logodds_transfer(p, rng.normal(0, 3, 5))
            self.assertTrue(np.all(q >= 0))
            self.assertAlmostEqual(q.sum(), 1.0)

    def test_logodds_exact_under_logit_additive_truth(self):
        rng = np.random.default_rng(1)
        for _ in range(20):
            base_a, base_b, shift = rng.normal(size=(3, 4))
            pa, pb = ds.softmax(base_a), ds.softmax(base_b)
            dlogit = np.log(ds.softmax(base_a + shift)) - np.log(pa)
            np.testing.assert_allclose(tool.logodds_transfer(pb, dlogit), ds.softmax(base_b + shift), atol=1e-12)

    def test_noiseless_transfer_exact_when_dose_frozen(self):
        for s in SEEDS:
            w = tool.freeze_dose(ds.make_world(s), 4)
            m, p = tool.population_transfer(w, 4, 1.0, 4.0)
            np.testing.assert_allclose(m, ds.true_means(w, 4.0, 4), atol=1e-12)
            np.testing.assert_allclose(p, ds.composition(w, 4.0, 4), atol=1e-12)
            w2 = ds.make_world(s)
            m2, _ = tool.population_transfer(w2, 4, 1.0, 4.0)
            self.assertGreater(np.abs(m2 - ds.true_means(w2, 4.0, 4)).max(), 1e-3)  # dose drift residual

    def test_proportion_difference_can_go_negative(self):
        q = tool.proportion_difference_transfer([0.05, 0.45, 0.5], [0.1, 0.4, 0.5], [0.3, 0.2, 0.5])
        self.assertLess(q.min(), 0.0)
        self.assertAlmostEqual(q.sum(), 1.0)
        q2 = tool.logodds_transfer([0.05, 0.45, 0.5], np.log([0.1, 0.4, 0.5]) - np.log([0.3, 0.2, 0.5]))
        self.assertGreater(q2.min(), 0.0)

    def test_pooled_shift_split_is_exact(self):
        for s in SEEDS:
            w = ds.make_world(s)
            e, c = tool.pooled_shift_parts(w, 2, 1.0)
            total = ds.population_mean(w, 1.0, 2) - ds.population_mean(w, 1.0)
            np.testing.assert_allclose(e + c, total, atol=1e-12)

    def test_typewise_beats_pooled_and_no_effect(self):
        for s in SEEDS:
            r = tool.run(s)["cell_level"]
            self.assertLess(r["typewise_logodds"]["type_mean_rmse"], r["pooled_shift"]["type_mean_rmse"])
            self.assertLess(r["typewise_logodds"]["comp_l1"], r["no_effect"]["comp_l1"] + 0.02)
            self.assertLess(r["pooled_shift"]["type_mean_rmse"], r["no_effect"]["type_mean_rmse"])

    def test_deterministic(self):
        self.assertEqual(tool.run(5), tool.run(5))


if __name__ == "__main__":
    unittest.main()
