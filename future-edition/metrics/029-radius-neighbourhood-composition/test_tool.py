import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


def rot(rng):
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    return q * np.sign(np.diag(r))


class TestNeighbourhood(unittest.TestCase):
    def test_rigid_invariance_and_self_similarity(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            x, l = tool.banded_tissue(rng, 300)
            C1, _, _ = tool.neighbour_matrix(x, l, 3, 0.25)
            C2, _, _ = tool.neighbour_matrix(x @ rot(rng).T + 4.0, l, 3, 0.25)
            np.testing.assert_allclose(C1, C2, atol=1e-12)
            self.assertAlmostEqual(tool.neighbourhood_similarity(C1, C1, [1, 1, 1]), 1.0)

    def test_rows_are_distributions(self):
        rng = np.random.default_rng(1)
        x, l = tool.banded_tissue(rng, 300)
        C, _, _ = tool.neighbour_matrix(x, l, 3, 0.25)
        np.testing.assert_allclose(C.sum(1), 1.0)

    def test_behaviour(self):
        for seed in range(4):
            out = tool.run(seed)
            p = out["predictions"]
            self.assertLess(out["shuffled_rows_vs_global_composition_max_abs"], 0.06)
            self.assertLess(p["labels_shuffled"]["similarity"], p["replicate"]["similarity"] - 0.2)
            self.assertLess(p["band_order_0_2_1"]["similarity"], p["replicate"]["similarity"])
            self.assertGreater(p["subsampled_30pct"]["similarity"], p["replicate"]["similarity"] - 0.06)
            ratio = p["subsampled_30pct"]["mean_neighbour_count"] / p["replicate"]["mean_neighbour_count"]
            self.assertTrue(0.2 < ratio < 0.4)


if __name__ == "__main__":
    unittest.main()
