import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gn_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestPerTargetLasso(unittest.TestCase):
    def test_orthonormal_design_is_soft_threshold(self):
        rng = np.random.default_rng(0)
        Q, _ = np.linalg.qr(rng.normal(size=(200, 6)))
        X = Q * np.sqrt(200)                       # X'X / n = I
        y = X @ np.array([1.0, -0.6, 0.0, 0.2, 0.0, -1.5]) + 0.1 * rng.normal(size=200)
        ols = X.T @ y / 200
        b = tool.lasso(X, y, 0.25)
        self.assertTrue(np.allclose(b, tool.soft(ols, 0.25), atol=1e-8))

    def test_kkt_and_lambda_max(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X = tool.standardise(rng.normal(size=(100, 8)))
            y = X[:, 0] - 0.5 * X[:, 3] + 0.5 * rng.normal(size=100)
            y -= y.mean()
            lam = 0.2
            b = tool.lasso(X, y, lam)
            g = X.T @ (y - X @ b) / 100
            nz = b != 0
            self.assertTrue(np.allclose(g[nz], lam * np.sign(b[nz]), atol=1e-6))
            self.assertLessEqual(np.abs(g[~nz]).max(), lam + 1e-6)
            self.assertTrue(np.all(tool.lasso(X, y, tool.lambda_max(X, y) * 1.0001) == 0))
            self.assertTrue(np.any(tool.lasso(X, y, tool.lambda_max(X, y) * 0.99) != 0))

    def test_zero_penalty_is_least_squares(self):
        rng = np.random.default_rng(1)
        X = rng.normal(size=(120, 5))
        X -= X.mean(0)
        y = X @ rng.normal(size=5) + rng.normal(size=120)
        y -= y.mean()
        self.assertTrue(np.allclose(tool.lasso(X, y, 0.0), np.linalg.lstsq(X, y, rcond=None)[0], atol=1e-6))

    def test_stability_selection_recovers_planted_edges(self):
        a_stab, a_marg = [], []
        for seed in range(4):
            rng = np.random.default_rng(seed)
            X, Y, truth = tool.simulate(rng)
            Ys = tool.standardise(Y)
            conf = tool.infer_network(X, Ys, n_sub=25, seed=seed)
            self.assertTrue(conf.min() >= 0 and conf.max() <= 1)
            a_stab.append(tool.auc(conf, truth))
            a_marg.append(tool.auc(np.abs(X.T @ Ys), truth))
            self.assertGreater(conf[truth].mean(), conf[~truth].mean() + 0.4)
        self.assertGreater(np.mean(a_stab), 0.9)
        self.assertGreater(np.mean(a_stab), np.mean(a_marg) + 0.08)

    def test_no_signal_gives_low_frequencies(self):
        rng = np.random.default_rng(2)
        X = tool.standardise(rng.normal(size=(150, 10)))
        y = rng.normal(size=150)
        f = tool.stability_selection(X, y, lam_frac=0.9, n_sub=40, rng=np.random.default_rng(0))
        self.assertLess(f.mean(), 0.2)

    def test_deterministic(self):
        self.assertEqual(tool.run_demo(3), tool.run_demo(3))


if __name__ == "__main__":
    unittest.main()
