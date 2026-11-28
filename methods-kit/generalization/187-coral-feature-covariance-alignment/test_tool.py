import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestCoral(unittest.TestCase):
    def test_covariance_matches_target_exactly_with_zero_reg_limit(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            Xs = rng.normal(size=(500, 6)) @ rng.normal(size=(6, 6))
            Xt = rng.normal(size=(400, 6)) @ rng.normal(size=(6, 6)) + 3
            Xa, _ = tool.coral(Xs, Xt, reg=1e-9)
            self.assertTrue(np.allclose(tool.covariance(Xa), tool.covariance(Xt), atol=1e-5))
            self.assertTrue(np.allclose(Xa.mean(0), Xt.mean(0), atol=1e-9))

    def test_regularised_form_is_exact_up_to_reg(self):
        # with reg, cov(aligned) = Cs^-1/2 Ct Cs^-1/2 style product: check the stated map
        rng = np.random.default_rng(0)
        Xs, Xt = rng.normal(size=(300, 4)), rng.normal(size=(300, 4)) * 2
        Xa, A = tool.coral(Xs, Xt, reg=1.0)
        self.assertTrue(np.allclose(Xa, (Xs - Xs.mean(0)) @ A + Xt.mean(0)))

    def test_identity_when_domains_identical(self):
        rng = np.random.default_rng(1)
        X = rng.normal(size=(300, 5)) @ rng.normal(size=(5, 5))
        Xa, _ = tool.coral(X, X, reg=1e-6)
        self.assertTrue(np.allclose(Xa, X, atol=1e-6))

    def test_improves_target_accuracy(self):
        gains, before, after = [], [], []
        for seed in range(12):
            rng = np.random.default_rng(seed)
            (Xs, ys), (Xt, yt) = tool.make_domains(rng, n=600, d=12, K=3, strength=1.5)
            Xa, _ = tool.coral(Xs, Xt, reg=1e-3)
            a0 = np.mean(tool.lda_predict(Xt, tool.lda_fit(Xs, ys, 3)) == yt)
            a1 = np.mean(tool.lda_predict(Xt, tool.lda_fit(Xa, ys, 3)) == yt)
            before.append(a0), after.append(a1)
            self.assertLess(tool.cov_distance(Xa, Xt), 1e-3 * tool.cov_distance(Xs, Xt) + 1e-9)
        self.assertGreater(np.mean(after), np.mean(before) + 0.04)

    def test_mean_option(self):
        rng = np.random.default_rng(2)
        Xs, Xt = rng.normal(size=(200, 3)), rng.normal(size=(200, 3)) + 5
        Xa, _ = tool.coral(Xs, Xt, match_mean=False)
        self.assertTrue(np.allclose(Xa.mean(0), Xs.mean(0), atol=1e-9))

    def test_loss_is_zero_for_same_covariance(self):
        X = np.random.default_rng(3).normal(size=(100, 4))
        self.assertAlmostEqual(tool.cov_distance(X, X + 7), 0.0, places=12)


if __name__ == "__main__":
    unittest.main()
