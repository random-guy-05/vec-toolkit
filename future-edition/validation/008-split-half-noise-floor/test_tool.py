import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestSplitHalf(unittest.TestCase):
    def test_monte_carlo_matches_closed_form(self):
        for seed in range(3):
            r = tool.simulate(seed, mc=400)
            self.assertAlmostEqual(r["sd_monte_carlo_fresh_truths"] / r["sd_closed_form"], 1.0, delta=0.15)

    def test_split_half_matches_closed_form(self):
        ratios = [tool.simulate(seed, mc=10)["sd_split_half"] / tool.simulate(seed, mc=10)["sd_closed_form"]
                  for seed in range(6)]
        self.assertAlmostEqual(float(np.mean(ratios)), 1.0, delta=0.15)

    def test_inverse_sqrt_n_scaling(self):
        rng = np.random.default_rng(1)
        pop = tool.Population(rng)
        c1 = pop.mean + 0.3
        c2 = pop.mean - 0.1
        self.assertAlmostEqual(tool.closed_form_sd(c1, c2, pop.sigma, 100) /
                               tool.closed_form_sd(c1, c2, pop.sigma, 400), 2.0, places=10)

    def test_delta_population_identity(self):
        # E[Delta] equals the population-mean difference: the 1/N bias term cancels
        rng = np.random.default_rng(2)
        pop = tool.Population(rng)
        c1, c2 = pop.mean + rng.normal(0, .3, pop.mean.size), pop.mean + rng.normal(0, .3, pop.mean.size)
        d = np.mean([tool.delta(c1, c2, pop.sample(200)) for _ in range(500)])
        ref = np.mean((c1 - pop.mean) ** 2) - np.mean((c2 - pop.mean) ** 2)
        sd = tool.closed_form_sd(c1, c2, pop.sigma, 200)
        self.assertLess(abs(d - ref), 4 * sd / np.sqrt(500))

    def test_required_n(self):
        self.assertEqual(tool.required_n(1.0, 1.0, 100, z=2.0), 400)


if __name__ == "__main__":
    unittest.main()
