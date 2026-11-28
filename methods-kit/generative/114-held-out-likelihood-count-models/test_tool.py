import importlib.util
import math
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("generative_tool_%s" % os.path.basename(_HERE).split("-")[0],
                                               os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestHeldOutLikelihood(unittest.TestCase):
    def test_lgamma_matches_math(self):
        x = np.r_[0.05, 0.5, 1.0, 1.5, 3.7, 10.0, 123.4, 1e4]
        np.testing.assert_allclose(tool.lgamma(x), [math.lgamma(v) for v in x], rtol=1e-12, atol=1e-12)

    def test_logpmfs_match_brute_force(self):
        for y in (0, 1, 4, 17, 60):
            for mu, size in ((0.4, 0.3), (5.0, 2.0), (30.0, 50.0)):
                p = mu / (mu + size)
                ref = (math.lgamma(y + size) - math.lgamma(size) - math.lgamma(y + 1)
                       + size * math.log(1 - p) + y * math.log(p))
                self.assertAlmostEqual(float(tool.nb_logpmf(np.float64(y), mu, size)), ref, places=10)
                self.assertAlmostEqual(float(tool.poisson_logpmf(np.float64(y), mu)),
                                       y * math.log(mu) - mu - math.lgamma(y + 1), places=10)

    def test_nb_pmf_sums_to_one_and_tends_to_poisson(self):
        y = np.arange(400.0)
        self.assertAlmostEqual(float(np.exp(tool.nb_logpmf(y, 12.0, 1.5)).sum()), 1.0, places=9)
        np.testing.assert_allclose(tool.nb_logpmf(y[:40], 6.0, 1e7), tool.poisson_logpmf(y[:40], 6.0), atol=1e-4)

    def test_poisson_em_training_loglik_is_monotone(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            Y, _ = tool.simulate_groups(rng, 300)
            _, hist = tool.fit_mixture(Y, 3 + seed % 2, "poisson", rng, restarts=1)
            self.assertTrue(np.all(np.diff(hist) >= -1e-8 * abs(hist[-1])))

    def test_training_loglik_never_falls_with_K_but_held_out_picks_true_K(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            Y, _ = tool.simulate_groups(rng, 1000)
            res, _ = tool.compare(Y[:500], Y[500:], range(1, 6), rng)
            train = [res[("nb", K)][0] for K in range(1, 6)]
            held = [res[("nb", K)][1] for K in range(1, 6)]
            self.assertTrue(np.all(np.diff(train) > -0.01))
            self.assertEqual(int(np.argmax(held)) + 1, 3)
            # the correct noise model beats every Poisson mixture on new cells
            self.assertGreater(max(held), max(res[("poisson", K)][1] for K in range(1, 6)) + 1.0)

    def test_on_poisson_data_nb_matches_poisson(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            Y, _ = tool.simulate_groups(rng, 1000, poisson=True)
            pp, _ = tool.fit_mixture(Y[:500], 3, "poisson", rng)
            pn, _ = tool.fit_mixture(Y[:500], 3, "nb", rng)
            a = tool.mixture_loglik_per_cell(Y[500:], pp, "poisson")
            b = tool.mixture_loglik_per_cell(Y[500:], pn, "nb")
            self.assertLess(abs(float((b - a).mean())), 0.1)
            self.assertGreater(np.median(pn["size"]), 50.0)

    def test_paired_difference_se(self):
        rng = np.random.default_rng(0)
        a = rng.normal(size=10000)
        m, se = tool.paired_difference(a + 0.5, a)
        self.assertAlmostEqual(m, 0.5, places=12)
        self.assertAlmostEqual(se, 0.0, places=12)
        m, se = tool.paired_difference(a, np.zeros_like(a))
        self.assertAlmostEqual(se, 0.01, delta=0.0005)

    def test_deterministic(self):
        self.assertEqual(tool.run_demo(1), tool.run_demo(1))


if __name__ == "__main__":
    unittest.main()
