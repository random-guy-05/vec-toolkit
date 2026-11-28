import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestSplitConformal(unittest.TestCase):
    def test_quantile_rank(self):
        s = np.arange(1, 20.0)                                   # n = 19
        self.assertEqual(tool.conformal_quantile(s, 0.1), 18.0)  # ceil(20 * .9) = 18
        self.assertEqual(tool.conformal_quantile(s, 0.05), 19.0)
        self.assertEqual(tool.conformal_quantile(s, 0.01), float("inf"))

    def test_marginal_coverage_exact_in_expectation(self):
        n_cal, alpha = 99, 0.1                                   # expected coverage k/(n+1) = 0.90
        covs = []
        for r in range(150):
            rng = np.random.default_rng(r)
            covs.append(tool.coverage(tool.fit_split_conformal(rng, 300, n_cal, alpha, False), seed=r)[0])
        self.assertAlmostEqual(np.mean(covs), 0.90, delta=0.01)
        self.assertGreaterEqual(np.min(covs), 0.80)

    def test_coverage_holds_for_other_alpha(self):
        for alpha in (0.05, 0.2):
            covs = [tool.coverage(tool.fit_split_conformal(np.random.default_rng(r), 300, 199, alpha, False), seed=r)[0] for r in range(60)]
            self.assertGreaterEqual(np.mean(covs), 1 - alpha - 0.01)
            self.assertLessEqual(np.mean(covs), 1 - alpha + 1 / 200 + 0.01)

    def test_holds_even_with_a_bad_model(self):
        # a constant predictor is a terrible model, coverage must still hold
        covs = []
        for r in range(80):
            rng = np.random.default_rng(r)
            tca, yca = tool.simulate(rng, 99)
            tn, yn = tool.simulate(rng, 3000)
            lo, hi = tool.split_conformal(np.zeros(99), yca, np.zeros(3000), 0.1)
            covs.append(np.mean((yn >= lo) & (yn <= hi)))
        self.assertAlmostEqual(np.mean(covs), 0.90, delta=0.015)

    def test_normalised_is_more_even_across_noise_levels(self):
        gap = {False: [], True: []}
        for norm in (False, True):
            for r in range(30):
                pr = tool.fit_split_conformal(np.random.default_rng(r), 400, 199, 0.1, norm)
                q = tool.coverage(pr, 0, 0.25, 2000, seed=r)[0]
                n = tool.coverage(pr, 0.75, 1.0, 2000, seed=r)[0]
                gap[norm].append(abs(q - n))
        self.assertLess(np.mean(gap[True]), 0.6 * np.mean(gap[False]))

    def test_coverage_breaks_under_shift(self):
        pr = tool.fit_split_conformal(np.random.default_rng(1), 300, 99, 0.1, False)
        self.assertLess(tool.coverage_shift(pr), 0.8)


if __name__ == "__main__":
    unittest.main()
