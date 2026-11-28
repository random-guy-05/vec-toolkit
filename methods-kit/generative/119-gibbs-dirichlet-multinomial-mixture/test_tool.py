import unittest

import numpy as np

import tool


class CompositionGibbsTests(unittest.TestCase):
    def test_predictive_evidence_for_one_observation(self):
        np.testing.assert_allclose(np.exp(tool.log_evidence([0, 1], [2, 8])), 0.8)
        prob = tool.label_probability(np.log([0.2, 0.8]), np.array([2, 0]), np.array([1, 1]))
        np.testing.assert_allclose(prob, [3 / 7, 4 / 7])

    def test_single_row_chain_matches_exact_posterior(self):
        for seed in (0, 7, 22):
            observed = tool.gibbs([[0, 1]], [[8, 2], [2, 8]], [1, 3],
                                  np.random.default_rng(seed), draws=1500)[0]
            np.testing.assert_allclose(observed, [1 / 13, 12 / 13], atol=0.025)
