import math
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestTieRarity(unittest.TestCase):
    def test_bits_formula(self):
        vals = np.array([[1.0], [1.0], [2.0], [3.0], [4.0], [5.0], [6.0], [7.0]])
        b = tool.pair_bits(vals, [0])
        self.assertEqual(list(b), [(0, 1)])
        self.assertAlmostEqual(b[(0, 1)][0], math.log2(8 / 2))
        vals3 = np.array([[1.0], [1.0], [1.0], [2.0], [3.0], [4.0]])
        self.assertAlmostEqual(tool.pair_bits(vals3, [0])[(0, 2)][0], math.log2(6 / 3))

    def test_multiplicity(self):
        np.testing.assert_array_equal(tool.multiplicity(np.array([5.0, 5.0, 1.0, 5.0])), [3, 3, 1, 3])

    def test_classification(self):
        for seed in (1, 2, 3):
            out = tool.run(seed)
            kinds = {c["metric"]: c["kind"] for c in out["columns"]}
            self.assertEqual(kinds["de"], "lattice")
            self.assertEqual(kinds["d2"], "capped")
            self.assertEqual(kinds["mmd"], "continuous")

    def test_planted_pairs_on_top(self):
        for seed in (4, 5, 6, 7):
            out = tool.run(seed)
            top2 = sorted(sorted(p["rows"]) for p in out["top_pairs"][:2])
            self.assertEqual(top2, sorted(out["planted_pairs"]))

    def test_birthday_bound_matches_simulation(self):
        rng = np.random.default_rng(11)
        obs, exp = 0, 0.0
        for _ in range(5):
            col = np.round(rng.normal(50, 1.0, 2000), 4)
            obs += tool.tie_pair_count(col)
            exp += tool.expected_tie_pairs(col)
        self.assertLess(abs(obs - exp) / exp, 0.25)
        self.assertAlmostEqual(exp / 5, 1999 * 1000 * 1e-4 / (2 * math.sqrt(math.pi)), delta=5)

    def test_poisson_sf(self):
        self.assertAlmostEqual(tool.poisson_sf(1, 2.0), 1 - math.exp(-2))
        self.assertEqual(tool.poisson_sf(0, 3.0), 1.0)

    def test_clean_board_few_ties(self):
        for seed in (8, 9, 10):
            _, vals, _ = tool.make_board(seed, plant=False)
            for m in (1, 2, 3, 5, 6):
                self.assertLessEqual(tool.tie_pair_count(vals[:, m]), 3)


if __name__ == "__main__":
    unittest.main()
