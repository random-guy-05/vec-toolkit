import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestHarmony(unittest.TestCase):
    def test_single_cluster_ridge_matches_closed_form(self):
        # K = 1: beta_b = N_b (m_b - a) / (N_b + lam), a = sum w_b m_b / sum w_b with w_b = N_b lam / (N_b + lam)
        for seed in range(4):
            rng = np.random.default_rng(seed)
            batch = rng.integers(0, 3, 90)
            Z = rng.normal(size=(90, 4)) + 2.0 * batch[:, None]
            lam = [0.5, 1.0, 5.0, 20.0][seed]
            out = tool.moe_correct(Z, np.ones((1, 90)), tool._onehot(batch), lam)
            N = np.bincount(batch, minlength=3).astype(float)
            m = np.array([Z[batch == b].mean(0) for b in range(3)])
            w = N * lam / (N + lam)
            a = (w[:, None] * m).sum(0) / w.sum()
            beta = (N / (N + lam))[:, None] * (m - a)
            self.assertTrue(np.allclose(out, Z - beta[batch], atol=1e-9))

    def test_single_batch_is_left_unchanged(self):
        for seed in range(3):
            Z = np.random.default_rng(seed).normal(size=(200, 6)) * 3
            self.assertTrue(np.allclose(tool.harmony(Z, np.zeros(200, int), K=5, seed=seed), Z, atol=1e-8))

    def test_hard_type_clusters_equalise_batch_centroids(self):
        for seed in range(4):
            Z, batch, typ, _ = tool.simulate(seed)
            R = tool._onehot(typ)
            Zc = tool.moe_correct(Z, R, tool._onehot(batch), lam=1e-6)
            self.assertLess(tool.batch_gap(Zc, batch, typ), 1e-4)
            self.assertGreater(tool.batch_gap(Z, batch, typ), 3.0)

    def test_harmony_removes_batch_and_keeps_types(self):
        for seed in range(5):
            Z, batch, typ, _ = tool.simulate(seed)
            H = tool.harmony(Z, batch, theta=2.0, seed=seed)
            self.assertLess(tool.batch_gap(H, batch, typ), 0.3 * tool.batch_gap(Z, batch, typ))
            pur, ent = tool.knn_stats(H, batch, typ)
            self.assertGreater(pur, 0.98)
            self.assertGreater(ent, 0.7)

    def test_diversity_penalty_balances_clusters(self):
        def cluster_entropy(R, Phi):
            O = R @ Phi.T
            p = O / O.sum(1, keepdims=True)
            h = -(p * np.log(np.maximum(p, 1e-300))).sum(1)
            return float((h * R.sum(1)).sum() / R.sum())
        for seed in range(4):
            Z, batch, typ, _ = tool.simulate(seed)
            Zc, Phi = tool._unit(Z), tool._onehot(batch)
            Y = tool.kmeans_init(Zc, 20, np.random.default_rng(seed))
            hs = [cluster_entropy(tool.soft_cluster(Zc, Y, Phi, theta=th, rng=np.random.default_rng(1))[0], Phi)
                  for th in (0.0, 1.0, 4.0)]
            self.assertTrue(hs[0] < hs[1] < hs[2])

    def test_rotation_equivariance(self):
        for seed in range(3):
            Z, batch, typ, _ = tool.simulate(seed, n_per_batch=(150, 150, 150))
            Q, _ = np.linalg.qr(np.random.default_rng(50 + seed).normal(size=(Z.shape[1],) * 2))
            H = tool.harmony(Z, batch, seed=seed)
            HQ = tool.harmony(Z @ Q, batch, seed=seed)
            self.assertTrue(np.allclose(H @ Q, HQ, atol=1e-6))

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertIn("harmony_theta2", out["moderate_batch_effect"])


if __name__ == "__main__":
    unittest.main()
