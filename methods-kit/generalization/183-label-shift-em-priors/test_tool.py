import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

MU = np.array([[0, 0], [2.0, 0], [0, 2.0], [2.0, 2.0]])
PS = np.full(4, 0.25)


def _setup(seed, p_new, n=4000):
    rng = np.random.default_rng(seed)
    Xtr, ytr = tool.sample(rng, 4000, PS, MU)
    model = tool.lda_fit(Xtr, ytr, 4)
    Xn, yn = tool.sample(rng, n, p_new, MU)
    return rng, model, Xn, yn


class TestLabelShift(unittest.TestCase):
    def test_recovers_planted_priors(self):
        p_new = np.array([0.5, 0.3, 0.15, 0.05])
        for seed in range(8):
            _, model, Xn, _ = _setup(seed, p_new)
            res = tool.em_priors(tool.lda_proba(Xn, model), model[2])
            self.assertLess(np.max(np.abs(res["prior"] - p_new)), 0.04)
            self.assertAlmostEqual(res["prior"].sum(), 1.0, places=9)

    def test_no_shift_stays_at_source(self):
        for seed in range(5):
            _, model, Xn, _ = _setup(seed, PS)
            res = tool.em_priors(tool.lda_proba(Xn, model), model[2])
            self.assertLess(np.max(np.abs(res["prior"] - PS)), 0.04)

    def test_loglik_monotone(self):
        _, model, Xn, _ = _setup(1, np.array([0.6, 0.2, 0.1, 0.1]))
        res = tool.em_priors(tool.lda_proba(Xn, model), model[2])
        self.assertTrue(np.all(np.diff(res["loglik"]) >= -1e-9))

    def test_em_beats_naive_counting(self):
        p_new = np.array([0.6, 0.25, 0.1, 0.05])
        e_em, e_naive = [], []
        for seed in range(8):
            _, model, Xn, _ = _setup(seed, p_new)
            P = tool.lda_proba(Xn, model)
            e_em.append(np.abs(tool.em_priors(P, model[2])["prior"] - p_new).max())
            e_naive.append(np.abs(np.bincount(P.argmax(1), minlength=4) / len(P) - p_new).max())
        self.assertLess(np.mean(e_em), 0.5 * np.mean(e_naive))

    def test_adjusted_posteriors_more_accurate(self):
        p_new = np.array([0.7, 0.2, 0.07, 0.03])
        a0, a1 = [], []
        for seed in range(8):
            _, model, Xn, yn = _setup(seed, p_new)
            P = tool.lda_proba(Xn, model)
            res = tool.em_priors(P, model[2])
            a0.append(np.mean(P.argmax(1) == yn))
            a1.append(np.mean(res["posterior"].argmax(1) == yn))
        self.assertGreater(np.mean(a1), np.mean(a0) + 0.01)

    def test_bbse_agrees(self):
        p_new = np.array([0.5, 0.3, 0.15, 0.05])
        for seed in range(5):
            rng, model, Xn, _ = _setup(seed, p_new)
            Xv, yv = tool.sample(rng, 4000, PS, MU)
            q = tool.bbse_priors(tool.lda_proba(Xv, model), yv, tool.lda_proba(Xn, model), 4)
            self.assertLess(np.max(np.abs(q - p_new)), 0.07)

    def test_first_step_is_mean_posterior(self):
        # at q = source prior the E-step leaves posteriors unchanged, so one
        # EM iteration returns their mean
        rng = np.random.default_rng(0)
        P = rng.dirichlet(np.ones(3), size=50)
        res = tool.em_priors(P, np.full(3, 1 / 3), iters=1)
        self.assertTrue(np.allclose(res["prior"], P.mean(0)))


if __name__ == "__main__":
    unittest.main()
