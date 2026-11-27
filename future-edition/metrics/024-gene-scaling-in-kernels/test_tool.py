import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestScaling(unittest.TestCase):
    def test_shares_are_distance_budget(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x = rng.normal(size=(60, 5)) * np.array([1, 2, 3, 4, 5])
            iu = np.triu_indices(60, 1)
            total = tool.sqdist(x, x)[iu].mean()
            per = [tool.sqdist(x[:, [j]], x[:, [j]])[iu].mean() / total for j in range(5)]
            np.testing.assert_allclose(per, tool.variance_shares(x), rtol=1e-9)

    def test_z_gives_equal_shares(self):
        for seed in range(3):
            t = tool.simulate(np.random.default_rng(seed))["truth"]
            sh = tool.variance_shares(tool.transform(t, "z", t))
            np.testing.assert_allclose(sh, 1 / t.shape[1], rtol=1e-9)

    def test_effective_genes_order_and_ranking_flip(self):
        for seed in range(4):
            r = tool.run(seed)["by_transform"]
            self.assertLess(r["raw"]["effective_genes"], r["log1p"]["effective_genes"])
            self.assertLess(r["log1p"]["effective_genes"], r["z"]["effective_genes"] + 1e-9)
            self.assertEqual(r["raw"]["worse"], "B")
            self.assertEqual(r["z"]["worse"], "A")


if __name__ == "__main__":
    unittest.main()
