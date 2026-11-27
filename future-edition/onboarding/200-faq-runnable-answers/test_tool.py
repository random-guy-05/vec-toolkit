import math
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402

SEEDS = [0, 1, 2, 3, 7]


class TestFAQ(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = {s: tool.run(s) for s in SEEDS}

    def test_every_answer_holds_across_seeds(self):
        for s, r in self.runs.items():
            bad = [e["id"] for e in r["faq"] if not e["answer_holds"]]
            self.assertEqual(bad, [], f"seed {s}")

    def test_entries_well_formed(self):
        ids = [q["id"] for q in tool.FAQ]
        self.assertEqual(len(ids), len(set(ids)))
        for q in tool.FAQ:
            self.assertTrue(q["question"].endswith("?"))
            self.assertGreater(len(q["answer"]), 40)
        self.assertTrue(any("format" in x for x in tool.NOT_ANSWERED_HERE))

    def test_binomial_tail_closed_forms(self):
        self.assertAlmostEqual(tool.binom_tail(3, 0.5, 2), 0.5)
        self.assertAlmostEqual(tool.binom_tail(10, 0.3, 1), 1 - 0.7 ** 10)
        self.assertEqual(tool.binom_tail(5, 0.2, 0), 1.0)
        for p, m in ((0.01, 10), (0.05, 3), (0.002, 1)):
            n = tool.cells_needed(p, m)
            self.assertGreaterEqual(tool.binom_tail(n, p, m), 0.95)
            self.assertLess(tool.binom_tail(n - 1, p, m), 0.95)
        # m = 1 has the closed form n = ceil(log(0.05) / log(1 - p))
        self.assertEqual(tool.cells_needed(0.002, 1), math.ceil(math.log(0.05) / math.log(1 - 0.002)))

    def test_noise_floor_formula(self):
        self.assertAlmostEqual(tool.expected_sq_mean_distance(2.0, 100, 400), 2.0 * (0.01 + 0.0025))
        rng = np.random.default_rng(0)
        d2 = [tool.mean_profile_distance(rng.normal(0, 2, (50, 20)), rng.normal(0, 2, (150, 20))) ** 2
              for _ in range(2000)]
        self.assertLess(abs(np.mean(d2) / tool.expected_sq_mean_distance(4.0, 50, 150) - 1), 0.05)

    def test_alignment_exact_and_strict(self):
        rng = np.random.default_rng(1)
        X = rng.integers(0, 9, (6, 4))
        genes = ["a", "b", "c", "d"]
        np.testing.assert_array_equal(tool.align_genes(X[:, [2, 0, 3, 1]], ["c", "a", "d", "b"], genes), X)
        with self.assertRaises(KeyError):
            tool.align_genes(X, genes, genes + ["e"])

    def test_invariances(self):
        rng = np.random.default_rng(2)
        xyz = rng.normal(size=(80, 3))
        R = tool.random_rotation(rng)
        self.assertAlmostEqual(np.linalg.det(R), 1.0)
        np.testing.assert_allclose(tool.pairwise_distance_quantiles(xyz),
                                   tool.pairwise_distance_quantiles(xyz @ R.T + 7.0), atol=1e-9)
        X = rng.poisson(3.0, (30, 5)) + 1
        np.testing.assert_allclose(tool.log_cpm(5 * X), tool.log_cpm(X), atol=1e-12)
        self.assertEqual(tool.voxel_dice(xyz, xyz, 0.5), 1.0)

    def test_jensen_on_any_counts(self):
        rng = np.random.default_rng(3)
        X = rng.negative_binomial(2, 0.3, (500, 10))
        self.assertTrue(np.all(np.log1p(X).mean(0) <= np.log1p(X.mean(0)) + 1e-12))

    def test_single_question_and_determinism(self):
        r = tool.run(7, only="Q5")
        self.assertEqual([e["id"] for e in r["faq"]], ["Q5"])
        self.assertEqual(r["faq"][0], self.runs[7]["faq"][4])
        self.assertEqual(tool.run(1), self.runs[1])


if __name__ == "__main__":
    unittest.main()
