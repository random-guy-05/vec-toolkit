import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestZSections(unittest.TestCase):
    def test_spacing_and_missing_sections_recovered(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            h = rng.uniform(5, 20)
            X = tool.ellipsoid_cloud(rng, 20000)
            Xs, sid, _, _ = tool.section(X, h, rng, z0=rng.uniform(-3, 3), drop_frac=0.1)
            det = tool.detect_sections(Xs[:, 2])
            self.assertTrue(det["sectioned"])
            self.assertAlmostEqual(det["spacing"], h, delta=1e-6 * h)
            missing_true = (sid.max() - sid.min() + 1) - len(np.unique(sid))
            self.assertEqual(det["n_missing"], missing_true)

    def test_continuous_cloud_not_flagged(self):
        for seed in range(3):
            X = tool.ellipsoid_cloud(np.random.default_rng(seed), 20000)
            self.assertFalse(tool.detect_sections(X[:, 2])["sectioned"])

    def test_sheppard_excess_variance_gaussian(self):
        # smooth density: Var(slab centre) = Var(z) + h^2/12; dequantising adds another h^2/12
        ex1, ex2 = [], []
        for seed in range(6):
            rng = np.random.default_rng(seed)
            h = 10.0
            X = rng.normal(0, 60.0, (200000, 3))
            Xs, _, _, _ = tool.section(X, h, rng, z0=rng.uniform(0, h))
            Xd = tool.correct(Xs, h, rng)
            ex1.append(Xs[:, 2].var() - X[:, 2].var())
            ex2.append(Xd[:, 2].var() - X[:, 2].var())
        self.assertAlmostEqual(np.mean(ex1), h * h / 12, delta=1.0)
        self.assertAlmostEqual(np.mean(ex2), 2 * h * h / 12, delta=1.5)

    def test_dequantised_z_stays_inside_slab(self):
        rng = np.random.default_rng(1)
        X = tool.ellipsoid_cloud(rng, 5000)
        Xs, sid, _, _ = tool.section(X, 8.0, rng)
        Xd = tool.correct(Xs, 8.0, rng)
        self.assertTrue(np.array_equal(np.floor(Xd[:, 2] / 8.0).astype(int), sid))

    def test_independent_offsets_are_partly_removed_random_walk_is_not(self):
        better, rw = [], []
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X = tool.ellipsoid_cloud(rng, 40000)
            Xs, sid, _, off = tool.section(X, 12.0, rng, drift_sd=6.0)
            det = tool.detect_sections(Xs[:, 2])
            better.append(tool._drift_scores(Xs, sid, off, det["levels"]))
            Xw, sidw, _, offw = tool.section(X, 12.0, rng, drift_sd=3.0, random_walk=True)
            rw.append(tool._drift_scores(Xw, sidw, offw, tool.detect_sections(Xw[:, 2])["levels"]))
        for b in better:
            self.assertLess(b["residual_rms_after_correction_um"], 0.85 * b["true_offset_rms_um"])
            self.assertGreater(b["est_vs_true_corr_x"], 0.5)
        ratio = np.mean([w["residual_rms_after_correction_um"] / w["true_offset_rms_um"] for w in rw])
        self.assertGreater(ratio, 0.85)

    def test_nn_vectors_flatten_after_sectioning_and_recover(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X = tool.ellipsoid_cloud(rng, 20000)
            Xs, _, _, _ = tool.section(X, 12.0, rng)
            c0, _ = tool.nn_vertical_cosine(X, 1000, seed)
            c1, _ = tool.nn_vertical_cosine(Xs, 1000, seed)
            c2, _ = tool.nn_vertical_cosine(tool.correct(Xs, 12.0, rng), 1000, seed)
            self.assertAlmostEqual(c0, 0.5, delta=0.04)
            self.assertLess(c1, 0.05)
            self.assertAlmostEqual(c2, 0.5, delta=0.05)

    def test_poisson_median_nn(self):
        rng = np.random.default_rng(3)
        L, n = 200.0, 8000
        X = rng.uniform(0, L, (n, 3))
        inner = np.all((X > 30) & (X < L - 30), axis=1)
        # use only interior queries to avoid the boundary deficit
        Xi = X[inner][:1500]
        sq = (X ** 2).sum(1)
        d2 = (Xi ** 2).sum(1)[:, None] + sq[None, :] - 2 * Xi @ X.T
        d2[d2 < 1e-9] = np.inf
        med = np.median(np.sqrt(d2.min(1)))
        self.assertAlmostEqual(med, tool.poisson_median_nn(n / L ** 3), delta=0.04 * med)

    def test_dice_identity_and_disjoint(self):
        X = tool.ellipsoid_cloud(np.random.default_rng(0), 1000)
        self.assertEqual(tool.occupancy_dice(X, X, 10.0), 1.0)
        self.assertEqual(tool.occupancy_dice(X, X + 1000.0, 10.0), 0.0)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertEqual(out["detection"]["true_missing"], out["detection"]["est_missing"])


if __name__ == "__main__":
    unittest.main()
