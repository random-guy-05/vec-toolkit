import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("cellstates_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestGMM(unittest.TestCase):
    def test_param_counts(self):
        self.assertEqual(tool.n_params(3, 5, "full"), 3 * 5 + 3 * 15 + 2)
        self.assertEqual(tool.n_params(3, 5, "diag"), 3 * 5 + 3 * 5 + 2)
        self.assertEqual(tool.n_params(1, 4, "spherical"), 4 + 1 + 0)

    def test_k1_is_closed_form_mle(self):
        X = np.random.default_rng(0).normal(0, 1, (300, 3)) @ np.array([[1, 0, 0], [.5, 1, 0], [0, .3, 2]])
        f = tool.fit_gmm(X, 1, "full", reg=0.0)
        mu, S = X.mean(0), np.cov(X.T, bias=True)
        np.testing.assert_allclose(f["means"][0], mu, atol=1e-10)
        np.testing.assert_allclose(f["covs"][0], S, atol=1e-10)
        D = X - mu
        ll = -0.5 * np.einsum("ij,jk,ik->i", D, np.linalg.inv(S), D) - 0.5 * np.linalg.slogdet(2 * np.pi * S)[1]
        self.assertAlmostEqual(f["loglik"], ll.sum(), places=6)

    def test_em_likelihood_never_decreases_and_posteriors_normalised(self):
        for seed in range(4):
            X, _ = tool.anisotropic_states(np.random.default_rng(seed), 3, 60, 4)
            for cov in ("spherical", "diag", "full"):
                f = tool.fit_gmm(X, 3, cov, np.random.default_rng(seed))
                self.assertTrue(np.all(np.diff(f["loglik_trace"]) > -1e-6))
                np.testing.assert_allclose(f["resp"].sum(1), 1.0, atol=1e-10)

    def test_bic_picks_planted_k(self):
        for seed in range(4):
            X, truth = tool.anisotropic_states(np.random.default_rng(seed), 3, 100, 5)
            fits = tool.scan_k(X, range(1, 6), "full", seed)
            self.assertEqual(min(fits, key=lambda k: fits[k]["bic"]), 3)
            self.assertGreater(tool.ari(fits[3]["resp"].argmax(1), truth), 0.95)

    def test_bic_penalty_grows_with_n_but_aic_does_not(self):
        X, _ = tool.anisotropic_states(np.random.default_rng(1), 2, 80, 3)
        f = tool.fit_gmm(X, 2, "full")
        pen_bic = f["bic"] + 2 * f["loglik"]
        self.assertAlmostEqual(pen_bic, f["n_params"] * np.log(len(X)), places=8)
        self.assertAlmostEqual(f["aic"] + 2 * f["loglik"], 2 * f["n_params"], places=8)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertEqual(out["gaussian_states"]["full"]["best_k_by_BIC"], 3)


if __name__ == "__main__":
    unittest.main()
