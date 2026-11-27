import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 7)
TS = (0, 1, 2, 3, 4, 5)


class TestLowRankTemporal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = {s: tool.run(s) for s in SEEDS}

    def test_noiseless_rank_and_exact_recovery(self):
        for s in SEEDS:
            nl = self.R[s]["noiseless"]
            sv = nl["shared_program_world"]["singular_values"]
            self.assertLess(sv[1] / sv[0], 1e-10)
            self.assertLess(nl["shared_program_world"]["rank1_quadratic_max_error_t8"], 1e-9)
            sv2 = nl["independent_curvature_world"]["singular_values"]
            self.assertLess(sv2[2] / sv2[0], 1e-10)
            self.assertLess(nl["independent_curvature_world"]["rank2_quadratic_max_error_t8"], 1e-9)

    def test_full_rank_equals_per_gene_fit(self):
        w = ds.make_world(3, curvature=0.05)
        M, sd = tool.stage_means(w, TS, 80, np.random.default_rng(3))
        for deg in (1, 2):
            a = tool.lowrank_extrap(TS, M, 7.5, len(TS), deg, sd)
            b = tool.per_gene_trend(TS, M, 7.5, deg)
            np.testing.assert_allclose(a, b, atol=1e-9)

    def test_rank_selection(self):
        for s in SEEDS:
            self.assertEqual(self.R[s]["linear_world"]["selected_rank"], 1)
            self.assertEqual(self.R[s]["shared_program_world"]["selected_rank"], 1)
            self.assertEqual(self.R[s]["independent_curvature_world"]["selected_rank"], 2)

    def test_no_free_lunch_for_linear_scores(self):
        # rank-1 truncation re-estimates the slope direction from the same data: same as per-gene linear
        for s in SEEDS:
            e = self.R[s]["linear_world"]["type_mean_rmse"]
            self.assertLess(abs(e["lowrank_linear_scores"] - e["per_gene_linear"]), 0.05 * e["per_gene_linear"])

    def test_shared_programme_gain(self):
        for s in SEEDS:
            e = self.R[s]["shared_program_world"]["type_mean_rmse"]
            self.assertLess(e["lowrank_quadratic_scores"], 0.6 * min(e["per_gene_linear"], e["per_gene_quadratic"]))
            self.assertLess(e["per_gene_linear"], e["copy_last"])

    def test_no_gain_when_curvature_is_gene_specific(self):
        for s in SEEDS:
            e = self.R[s]["independent_curvature_world"]["type_mean_rmse"]
            self.assertLess(abs(e["lowrank_quadratic_scores"] - e["per_gene_quadratic"]), 0.15 * e["per_gene_quadratic"])

    def test_deterministic(self):
        self.assertEqual(tool.run(7), self.R[7])


if __name__ == "__main__":
    unittest.main()
