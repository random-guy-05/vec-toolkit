import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 4, 7)


class TestStageCalibration(unittest.TestCase):
    def test_noiseless_projection_is_affine_in_true_time(self):
        for s in SEEDS:
            self.assertLess(tool.run(s)["noiseless_affine_residual_max"], 1e-9)

    def test_calibration_beats_labels(self):
        for s in SEEDS:
            r = tool.run(s)
            self.assertGreater(r["spearman_vs_truth"]["calibrated"], 0.9)
            self.assertGreater(r["spearman_vs_truth"]["calibrated"], r["spearman_vs_truth"]["labels"])
            self.assertLess(r["time_rmse_vs_truth"]["calibrated"], r["time_rmse_vs_truth"]["labels"])
            self.assertGreater(r["within_label_group_spearman"]["calibrated"], 0.5)
            # placement precision is better than the absolute gauge
            self.assertLessEqual(r["time_rmse_vs_truth"]["calibrated_after_best_affine_map"],
                                 r["time_rmse_vs_truth"]["calibrated"] + 1e-9)

    def test_affine_equivariance_and_gene_permutation(self):
        w = ds.make_world(5)
        rng = np.random.default_rng(5)
        labels, t_true, M = tool.make_specimens(w, rng)
        t1, _ = tool.calibrate(M, labels)
        t2, _ = tool.calibrate(M, 2 * labels + 1)
        np.testing.assert_allclose(t2, 2 * t1 + 1, atol=1e-8)
        perm = np.random.default_rng(0).permutation(M.shape[1])
        t3, _ = tool.calibrate(M[:, perm], labels)
        np.testing.assert_allclose(t3, t1, atol=1e-8)

    def test_iteration_converges(self):
        for s in SEEDS:
            self.assertLess(tool.run(s)["iteration_max_change"][-1], 0.01)

    def test_latest_specimen_selection(self):
        hits, lab_err, cal_err = 0, [], []
        for s in SEEDS:
            c = tool.run(s)["target"]["copy_latest_specimen"]
            hits += c["by_calibrated"]["true_t_of_pick"] == c["true_t_of_most_advanced"]
            lab_err.append(c["by_label"]["rmse"]); cal_err.append(c["by_calibrated"]["rmse"])
        self.assertGreaterEqual(hits, len(SEEDS) - 1)
        self.assertLess(np.mean(cal_err), np.mean(lab_err))

    def test_absolute_extrapolation_not_improved(self):
        # the time axis is anchored only by the noisy labels, so trajectory extrapolation is about equal
        for s in SEEDS:
            e = tool.run(s)["target"]["trajectory_extrap_rmse"]
            self.assertLess(abs(e["fit_on_labels"] - e["fit_on_calibrated"]),
                            0.25 * max(e["fit_on_labels"], e["fit_on_calibrated"]))

    def test_deterministic(self):
        self.assertEqual(tool.run(9), tool.run(9))


if __name__ == "__main__":
    unittest.main()
