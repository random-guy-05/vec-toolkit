import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestScalingClipping(unittest.TestCase):
    def test_on_off_gene_closed_forms(self):
        rng = np.random.default_rng(0)
        n = 4000
        for m in (5, 10, 25, 40, 80, 200):
            p = m / n
            for c in (5.0, 10.0, 20.0):
                y = np.zeros(n)
                y[rng.choice(n, m, replace=False)] = rng.uniform(0.5, 5.0)
                z = tool.scale_genes(y[:, None])[:, 0]
                self.assertAlmostEqual(z.max(), float(tool.binary_gene_z(p)), places=9)
                zc = tool.scale_genes(y[:, None], clip=c)[:, 0]
                self.assertAlmostEqual(zc.var(), float(tool.clipped_binary_variance(p, c)), places=9)
                self.assertEqual(bool(zc.max() < z.max()), p < tool.clip_fraction_threshold(c))

    def test_clip_at_sqrt_n_minus_1_never_bites(self):
        # Samuelson's inequality: |x_i - mean| <= sd * sqrt(n - 1) with the ddof=0 sd.
        for seed in range(5):
            rng = np.random.default_rng(seed)
            n = int(rng.integers(20, 300))
            Y = rng.standard_exponential((n, 30)) ** 3
            Y[:, 0] = 0
            Y[0, 0] = 1.0                                   # extreme on/off gene: one cell
            Z = tool.scale_genes(Y)
            self.assertTrue(np.allclose(tool.scale_genes(Y, clip=np.sqrt(n - 1) + 1e-12), Z))
            self.assertAlmostEqual(Z[0, 0], np.sqrt(n - 1), places=9)

    def test_scaled_pca_ignores_gene_units_but_centring_does_not(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            Y = rng.normal(size=(200, 20)) @ rng.normal(size=(20, 20))
            a, b = rng.uniform(0.1, 10, 20), rng.normal(0, 5, 20)
            for mode, same in (("scale", True), ("center", False)):
                s1, _ = tool.pca(tool.prepare(Y, mode), 3)
                s2, _ = tool.pca(tool.prepare(Y * a + b, mode), 3)
                agree = np.allclose(np.abs(s1), np.abs(s2), atol=1e-8)
                self.assertEqual(agree, same)

    def test_purity_and_capture_match_brute_force(self):
        rng = np.random.default_rng(3)
        S = rng.normal(size=(60, 4))
        r = np.zeros(60, bool)
        r[:8] = True
        S[:8] += 1.5
        k = 5
        frac = []
        for i in np.nonzero(r)[0]:
            d = np.linalg.norm(S - S[i], axis=1)
            d[i] = np.inf
            frac.append(r[np.argsort(d)[:k]].mean())
        self.assertAlmostEqual(tool.rare_neighbour_purity(S, r, k), float(np.mean(frac)), places=12)
        V = np.linalg.qr(rng.normal(size=(10, 3)))[0].T
        u = np.zeros(10)
        u[[1, 4]] = 1 / np.sqrt(2)
        self.assertAlmostEqual(tool.direction_capture(V, [1, 4]), float(np.linalg.norm(V @ u) ** 2), places=12)
        V[0] = u
        V = np.linalg.qr(V.T)[0].T
        self.assertAlmostEqual(tool.direction_capture(V, [1, 4]), 1.0, places=12)

    def test_very_rare_type_needs_scaling_and_is_lost_by_clip_10(self):
        for seed in range(3):
            Y, r, mk, _ = tool.simulate(seed, n_rare=5)
            res = tool.compare(Y, r, mk)
            self.assertLess(res["center_only"]["marker_direction_capture"], 0.05)
            self.assertGreater(res["scaled"]["marker_direction_capture"], 0.4)
            self.assertGreater(res["scaled"]["rare_neighbour_purity"], 0.7)
            self.assertLess(res["scaled_clip_10"]["marker_direction_capture"],
                            res["scaled"]["marker_direction_capture"] - 0.2)
            self.assertEqual(res["scaled_clip_sqrt_n"], res["scaled"])

    def test_clip_10_harmless_above_one_percent(self):
        for seed in range(3):
            Y, r, mk, _ = tool.simulate(seed, n_rare=40)
            res = tool.compare(Y, r, mk)
            self.assertGreater(res["scaled_clip_10"]["mean_marker_variance"], 0.97)
            self.assertAlmostEqual(res["scaled_clip_10"]["marker_direction_capture"],
                                   res["scaled"]["marker_direction_capture"], delta=0.03)


if __name__ == "__main__":
    unittest.main()
