import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 7)
_CACHE = {}


def run(s):
    if s not in _CACHE:
        _CACHE[s] = tool.run(s)
    return _CACHE[s]


class TestSpatialTransfer(unittest.TestCase):
    def test_normalised_transfer_invariant_to_scale_and_translation(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            w = ds.make_world(s)
            rp, rl, rX = ds.sample_spatial(w, 1.0, 600, rng)
            tp, _, _ = ds.sample_spatial(w, 2.0, 400, rng)
            a = tool.knn_transfer(rp, rl, rX, tp, 7, "rms", w.K)
            b = tool.knn_transfer(rp, rl, rX, tp * 3.7 + np.array([5.0, -2.0, 1.0]), 7, "rms", w.K)
            np.testing.assert_array_equal(a[0], b[0])
            np.testing.assert_allclose(a[1], b[1])

    def test_raw_degrades_with_growth_normalised_does_not(self):
        for s in SEEDS:
            g = run(s)["growth_sweep"]
            raw = [g[k]["raw_k10_accuracy"] for k in ("growth=0.25", "growth=0.5", "growth=1.0")]
            rms = [g[k]["rms_k10_accuracy"] for k in g]
            self.assertTrue(raw[0] > raw[1] > raw[2], (s, raw))
            self.assertEqual(len(set(rms)), 1)  # positions only rescale with growth
            self.assertGreater(rms[0], 0.85)
            self.assertGreater(g["growth=0.5"]["rms_k10_accuracy"], g["growth=0.5"]["raw_k10_accuracy"])

    def test_k_tradeoff(self):
        for s in SEEDS:
            m = run(s)["main_scenario_growth_0.25"]
            e = {k: m[f"rms_k{k}"]["expr_rmse_vs_noise_free_mean"] for k in (1, 10, 300)}
            self.assertLess(e[10], e[1])    # averaging removes reference-cell noise
            self.assertLess(e[10], e[300])  # too many neighbours blur the spatial gradient
            self.assertGreaterEqual(m["rms_k10"]["label_accuracy"], m["rms_k300"]["label_accuracy"])

    def test_type_shift_and_random_floor(self):
        for s in SEEDS:
            m = run(s)["main_scenario_growth_0.25"]
            self.assertLess(m["rms_k10_plus_type_shift"]["expr_rmse_vs_noise_free_mean"],
                            m["rms_k10"]["expr_rmse_vs_noise_free_mean"])
            self.assertLess(m["random_type_blind"]["label_accuracy"], 0.45)
            self.assertGreater(m["random_type_blind"]["expr_rmse_vs_cells"], m["rms_k10"]["expr_rmse_vs_cells"])

    def test_deterministic(self):
        self.assertEqual(tool.run(5), tool.run(5))


if __name__ == "__main__":
    unittest.main()
