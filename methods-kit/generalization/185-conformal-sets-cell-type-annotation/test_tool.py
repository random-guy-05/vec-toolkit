import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _run(seed, alpha, method, n_cal=500):
    rng = np.random.default_rng(seed)
    Xtr, ytr = tool.make_data(rng, 1500, tool.MU)
    Xca, yca = tool.make_data(rng, n_cal, tool.MU)
    Xte, yte = tool.make_data(rng, 3000, tool.MU)
    m = tool.lda_fit(Xtr, ytr, len(tool.MU))
    q = tool.calibrate(tool.lda_proba(Xca, m), yca, alpha, method)
    return tool.prediction_sets(tool.lda_proba(Xte, m), q, method), yte


class TestConformalSets(unittest.TestCase):
    def test_coverage_at_least_nominal(self):
        for method in ("lac", "aps"):
            for alpha in (0.05, 0.1, 0.2):
                cov = [tool.summarise(*_run(s, alpha, method))["coverage"] for s in range(80)]
                self.assertGreaterEqual(np.mean(cov), 1 - alpha - 0.008, (method, alpha))
                self.assertLessEqual(np.mean(cov), 1 - alpha + 0.03)

    def test_coverage_holds_for_random_probabilities(self):
        cov = []
        for s in range(40):
            rng = np.random.default_rng(s)
            P = rng.dirichlet(np.ones(5), size=800)
            y = rng.integers(0, 5, 800)
            q = tool.calibrate(P[:400], y[:400], 0.1)
            cov.append(tool.summarise(tool.prediction_sets(P[400:], q), y[400:])["coverage"])
        self.assertGreaterEqual(np.mean(cov), 0.89)

    def test_ambiguous_types_get_bigger_sets(self):
        size = []
        for s in range(10):
            sets, y = _run(s, 0.1, "lac")
            size.append([sets[y == k].sum(1).mean() for k in range(5)])
        size = np.mean(size, 0)
        self.assertGreater(min(size[3], size[4]), max(size[0], size[1], size[2]))

    def test_sets_shrink_as_alpha_grows(self):
        sizes = [tool.summarise(*_run(1, a, "lac"))["mean_set_size"] for a in (0.02, 0.1, 0.3)]
        self.assertTrue(sizes[0] > sizes[1] > sizes[2])

    def test_aps_scores_are_cumulative_mass(self):
        P = np.array([[0.5, 0.3, 0.2], [0.1, 0.1, 0.8]])
        S = tool.score_matrix(P, "aps")
        self.assertTrue(np.allclose(S, [[0.5, 0.8, 1.0], [0.9, 1.0, 0.8]]))

    def test_lac_set_is_probability_threshold(self):
        P = np.array([[0.6, 0.3, 0.1]])
        sets = tool.prediction_sets(P, 0.75, "lac")        # keep classes with p >= 0.25
        self.assertEqual(sets[0].tolist(), [True, True, False])


if __name__ == "__main__":
    unittest.main()
