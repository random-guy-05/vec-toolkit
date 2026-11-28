import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("representation_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

SEEDS = (0, 1, 2)


class TestPotentialDistance(unittest.TestCase):
    def test_kernel_and_operator(self):
        for seed in SEEDS:
            X = np.random.default_rng(seed).standard_normal((60, 5))
            K = tool.alpha_decay_kernel(X, knn=5, alpha=10)
            self.assertTrue(np.allclose(K, K.T))
            self.assertTrue(np.all(K >= 0) and np.all(K <= 1.0 + 1e-12))
            self.assertTrue(np.allclose(np.diag(K), 1.0))
            P = tool.diffusion_operator(K)
            for t in (1, 4, 13):
                self.assertTrue(np.allclose(np.linalg.matrix_power(P, t).sum(1), 1.0))

    def test_large_alpha_approaches_knn_indicator(self):
        X = np.random.default_rng(3).standard_normal((50, 4))
        D = np.sqrt(tool.sq_dists(X))
        eps = np.sort(D, 1)[:, 5]
        A = tool.alpha_decay_kernel(X, knn=5, alpha=200)
        inside = (D < 0.98 * eps[:, None]) & (D < 0.98 * eps[None, :])     # within both cells' k-th distance
        far = (D > 1.02 * eps[:, None]) & (D > 1.02 * eps[None, :])         # outside both
        self.assertTrue(np.all(A[inside] > 0.98))
        self.assertTrue(np.all(A[far] < 0.02))

    def test_von_neumann_entropy_nonincreasing(self):
        for seed in SEEDS:
            X = np.random.default_rng(seed).standard_normal((80, 6))
            K = tool.alpha_decay_kernel(X, 5, 10)
            v = tool.von_neumann_entropy(K, np.arange(0, 40))
            self.assertTrue(np.all(np.diff(v) <= 1e-12))
            d = K.sum(1)
            n_nonzero = np.sum(np.abs(np.linalg.eigvalsh(K / np.sqrt(np.outer(d, d)))) > 1e-12)
            self.assertAlmostEqual(v[0], np.log(n_nonzero), places=10)   # t = 0: uniform over eigenvalues

    def test_knee_point_on_known_curve(self):
        x = np.arange(1, 41)
        for knee in (5, 10, 20):
            y = np.where(x <= knee, 100 - 9 * (x - 1), 100 - 9 * (knee - 1) - 0.2 * (x - knee))
            self.assertEqual(tool.knee_point(x, y), knee)

    def test_diffusion_distance_saturation_closed_form(self):
        # hard nearest-neighbour chain: P^t row i has support within t hops, so for |i - j| > 2t the rows are
        # disjoint and the diffusion distance is exactly sqrt(|p_i|^2 + |p_j|^2), whatever the separation
        n = 60
        K = np.eye(n) + np.eye(n, k=1) + np.eye(n, k=-1)
        P = tool.diffusion_operator(K)
        for t in (2, 4, 6):
            Pt = np.linalg.matrix_power(P, t)
            Dd = tool.diffusion_distance(P, t)
            i = 20
            for j in range(i + 2 * t + 1, n - t):
                self.assertAlmostEqual(Dd[i, j], np.sqrt(Pt[i] @ Pt[i] + Pt[j] @ Pt[j]), places=12)
            far = Dd[i, i + 2 * t + 1:n - t]
            self.assertLess(far.std(), 1e-9 + 0.01 * far.mean())

    def test_potential_distance_linear_on_gaussian_chain(self):
        # log of a Gaussian-like diffused profile is quadratic, so differences of potentials are linear in the
        # separation: potential distance proportional to separation, while diffusion distance flattens out
        Pc = tool.diffusion_operator(tool.alpha_decay_kernel(tool.chain(80), knn=4, alpha=2.0))
        sel = np.r_[20:40, 41:61]
        for t in (5, 10, 20):
            Dfree = tool.potential_distance(Pc, t, eps=1e-300)
            Dd = tool.diffusion_distance(Pc, t)
            sep = np.abs(sel - 40)
            r_pot = np.corrcoef(Dfree[40, sel], sep)[0, 1]
            r_dif = np.corrcoef(Dd[40, sel], sep)[0, 1]
            self.assertGreater(r_pot, 0.995)
            self.assertGreater(r_pot, r_dif + 0.01)
            self.assertGreater(Dfree[40, 70] / Dfree[40, 50], 2.5)      # separation 30 vs 10
            self.assertLess(Dd[40, 70] / Dd[40, 50], 1.6)

    def test_classical_mds_exact_and_smacof_lowers_stress(self):
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            Z = rng.standard_normal((40, 2))
            D = np.sqrt(tool.sq_dists(Z))
            self.assertLess(tool.stress(D, tool.classical_mds(D)), 1e-10)
            Dn = D * np.exp(0.3 * rng.standard_normal(D.shape))
            Dn = 0.5 * (Dn + Dn.T)
            np.fill_diagonal(Dn, 0)
            Y0 = tool.classical_mds(Dn)
            s = [tool.stress(Dn, tool.smacof(Dn, Y0, k)) for k in (0, 5, 20, 60)]
            self.assertTrue(all(b <= a + 1e-12 for a, b in zip(s, s[1:])))
            self.assertLess(s[-1], s[0])

    def test_tree_recovered_better_than_pca(self):
        for seed in SEEDS:
            X, lab, s, G = tool.make_tree(np.random.default_rng(seed))
            Y, info = tool.phate(X)
            iu = np.triu_indices(len(X), 1)
            De = np.sqrt(tool.sq_dists(X))
            sp_phate = tool.spearman(np.sqrt(tool.sq_dists(Y))[iu], G[iu])
            sp_pca = tool.spearman(np.sqrt(tool.sq_dists(tool.classical_mds(De)))[iu], G[iu])
            sp_pot = tool.spearman(info["potential_distance"][iu], G[iu])
            self.assertGreater(sp_pot, tool.spearman(De[iu], G[iu]) + 0.05)   # diffusion denoises the noisy genes
            self.assertGreater(sp_phate, sp_pca)
            self.assertGreater(sp_phate, 0.85)
            self.assertTrue(3 <= info["t"] <= 30)

    def test_tree_distance_matrix(self):
        X, lab, s, G = tool.make_tree(np.random.default_rng(0), n_per=20)
        self.assertTrue(np.allclose(G, G.T))
        self.assertTrue(np.allclose(np.diag(G), 0))
        # two daughter tips meet at the branch point: distance s_i + s_j
        i, j = np.where(lab == 1)[0][-1], np.where(lab == 2)[0][-1]
        self.assertAlmostEqual(G[i, j], s[i] + s[j])


if __name__ == "__main__":
    unittest.main()
