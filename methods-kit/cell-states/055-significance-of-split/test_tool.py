import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("cellstates_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

import math


class TestSigClust(unittest.TestCase):
    def test_ci_closed_form_for_1d_gaussian(self):
        X = np.random.default_rng(0).normal(size=(30000, 1))
        ci, _ = tool.cluster_index(X, np.random.default_rng(0))
        self.assertAlmostEqual(ci, 1 - 2 / math.pi, delta=0.005)

    def test_ci_in_unit_interval_and_small_for_two_populations(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            ci1, _ = tool.cluster_index(tool.make_dataset(rng, "one_spherical_gaussian"), rng)
            ci2, _ = tool.cluster_index(tool.make_dataset(rng, "two_populations", gap=8.0), rng)
            self.assertTrue(0 < ci2 < ci1 < 1)

    def test_pvalue_is_roughly_uniform_under_the_null(self):
        ps = [tool.sigclust_pvalue(tool.make_dataset(np.random.default_rng(s), "one_spherical_gaussian", n=100),
                                   np.random.default_rng(s + 1000), n_sim=50)[0] for s in range(30)]
        self.assertAlmostEqual(np.mean(ps), 0.5, delta=0.15)
        self.assertLessEqual(np.mean(np.array(ps) < 0.05), 0.15)

    def test_real_split_gets_the_smallest_possible_pvalue(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X = tool.make_dataset(rng, "two_populations", gap=6.0)
            p, _, _ = tool.sigclust_pvalue(X, rng, n_sim=100)
            self.assertAlmostEqual(p, 1 / 101)

    def test_naive_test_rejects_a_single_gaussian_sigclust_does_not(self):
        naive, sig = [], []
        for seed in range(6):
            rng = np.random.default_rng(seed)
            X = tool.make_dataset(rng, "one_spherical_gaussian")
            naive.append(tool.naive_split_pvalue(X, rng))
            sig.append(tool.sigclust_pvalue(X, rng, n_sim=60)[0])
        self.assertLess(max(naive), 1e-6)
        self.assertGreater(np.median(sig), 0.2)

    def test_covariance_null_handles_elongation_spherical_null_does_not(self):
        sph, cov = [], []
        for seed in range(5):
            rng = np.random.default_rng(seed)
            X = tool.make_dataset(rng, "one_elongated_gaussian")
            sph.append(tool.sigclust_pvalue(X, rng, n_sim=60, null="spherical")[0])
            cov.append(tool.sigclust_pvalue(X, rng, n_sim=60)[0])
        self.assertLess(np.median(sph), 0.05)
        self.assertGreater(np.median(cov), 0.1)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertLess(out["results"]["two_populations"]["p_sigclust_covariance_null"], 0.05)


if __name__ == "__main__":
    unittest.main()
