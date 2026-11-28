import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("representation_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

SEEDS = (0, 1, 2)


class TestEmbeddingDistortions(unittest.TestCase):
    def test_pca_is_an_isometry_for_planar_data(self):
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            B, _ = np.linalg.qr(rng.standard_normal((10, 2)))       # a random plane in 10 dimensions
            X = rng.standard_normal((80, 2)) * [5.0, 1.0] @ B.T + rng.standard_normal(10)
            Y = tool.pca(X)
            self.assertTrue(np.allclose(tool.sq_dists(X), tool.sq_dists(Y), atol=1e-8))

    def test_rms_radius_closed_form(self):
        rng = np.random.default_rng(0)
        for sd, d in ((0.5, 10), (2.0, 3)):
            Z = sd * rng.standard_normal((20000, d))
            r = tool.rms_radius(Z, np.zeros(len(Z), int))[0]
            self.assertAlmostEqual(r, sd * np.sqrt(d), delta=0.01 * sd * np.sqrt(d))

    def test_ratios_invariant_to_similarity_transform(self):
        rng = np.random.default_rng(4)
        X, lab = tool.distance_config(rng, per=30)
        Q, _ = np.linalg.qr(rng.standard_normal((10, 10)))
        X2 = 0.3 * X @ Q + 7.0
        D1, D2 = tool.centroid_distances(X, lab), tool.centroid_distances(X2, lab)
        self.assertAlmostEqual(D1[0, 2] / D1[0, 1], D2[0, 2] / D2[0, 1], places=10)
        r1, r2 = tool.rms_radius(X, lab), tool.rms_radius(X2, lab)
        self.assertTrue(np.allclose(r1 / r1[0], r2 / r2[0]))

    def test_tsne_equalises_cluster_spread_pca_keeps_it(self):
        for seed in SEEDS:
            X, lab = tool.spread_config(np.random.default_rng(seed), per=40)
            rd, rp, rt = (tool.rms_radius(Z, lab) for Z in (X, tool.pca(X), tool.tsne(X, 20, n_iter=300, seed=seed)))
            self.assertGreater(rd[2] / rd[0], 7)
            self.assertAlmostEqual((rp[2] / rp[0]) / (rd[2] / rd[0]), 1.0, delta=0.3)
            self.assertLess(rt[2] / rt[0], 1.5)

    def test_tsne_compresses_between_cluster_distances(self):
        for seed in SEEDS:
            X, lab = tool.distance_config(np.random.default_rng(seed), per=40)
            fd, fp, ft = (tool.centroid_distances(Z, lab) for Z in (X, tool.pca(X), tool.tsne(X, 20, n_iter=300, seed=seed)))
            ratio = lambda D: D[0, 2] / D[0, 1]
            self.assertGreater(ratio(fd), 5)
            self.assertAlmostEqual(ratio(fp), ratio(fd), delta=0.05 * ratio(fd))
            self.assertLess(ratio(ft), 2.0)

    def test_tsne_area_tracks_cell_number(self):
        for seed in SEEDS:
            X, lab = tool.count_config(np.random.default_rng(seed), counts=(30, 120))
            rd, rp, rt = (tool.rms_radius(Z, lab) for Z in (X, tool.pca(X), tool.tsne(X, 15, n_iter=300, seed=seed)))
            self.assertAlmostEqual(rd[1] / rd[0], 1.0, delta=0.15)
            # PC2 is fitted to the larger cluster's noise, so PCA inflates it a little; t-SNE much more
            self.assertAlmostEqual(rp[1] / rp[0], 1.0, delta=0.4)
            self.assertGreater(rt[1] / rt[0], 2.0)
            self.assertGreater(rt[1] / rt[0], 1.5 * rp[1] / rp[0])

    def test_tsne_still_keeps_local_structure(self):
        # the distortions are not a failure of t-SNE at its own task: clusters stay pure in the map
        for seed in SEEDS:
            X, lab = tool.spread_config(np.random.default_rng(seed), per=40)
            Y = tool.tsne(X, 20, n_iter=300, seed=seed)
            D = tool.sq_dists(Y)
            np.fill_diagonal(D, np.inf)
            nn = np.argsort(D, 1)[:, :10]
            self.assertGreater(np.mean(lab[nn] == lab[:, None]), 0.99)


if __name__ == "__main__":
    unittest.main()
