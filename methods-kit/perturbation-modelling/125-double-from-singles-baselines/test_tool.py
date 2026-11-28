import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("pm_125_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _mean_ratio(inter, prior, reps=15, seed0=0):
    g, a = [], []
    for s in range(reps):
        e = tool.evaluate(np.random.default_rng(seed0 + s), inter, prior)
        g.append(e["graph_prior"])
        a.append(e["additive"])
    return float(np.mean(g) / np.mean(a))


class TestDoubleBaselines(unittest.TestCase):
    def test_additive_is_exact_without_interaction_or_noise(self):
        rng = np.random.default_rng(0)
        S = rng.normal(size=(6, 10))
        pairs = [(0, 1), (2, 5), (3, 4)]
        D = np.array([S[a] + S[b] for a, b in pairs])
        self.assertTrue(np.allclose(tool.additive_prediction(S, pairs), D))
        W = np.eye(6)
        pg = tool.graph_prior_prediction(S, W, pairs[:2], D[:2], pairs[2:], shrink=1.0)
        self.assertTrue(np.allclose(pg, D[2:]))     # zero interactions in, zero interaction out

    def test_graph_prior_recovers_smooth_interactions(self):
        self.assertLess(_mean_ratio("smooth", "correct"), 0.5)

    def test_graph_prior_hurts_when_interactions_are_pair_specific(self):
        self.assertGreater(_mean_ratio("random", "correct"), 1.0)

    def test_wrong_graph_gives_much_less_than_correct_graph(self):
        wrong, right = _mean_ratio("smooth", "wrong"), _mean_ratio("smooth", "correct")
        self.assertGreater(wrong, 0.7)
        self.assertGreater(wrong, 5 * right)

    def test_interaction_smoothing_formula(self):
        # one known pair with interaction vector delta, weight w, shrink s -> prediction delta * w / (w + s)
        S = np.zeros((4, 3))
        delta = np.array([2.0, -1.0, 0.5])
        W = np.eye(4)
        W[0, 2] = W[2, 0] = 0.5
        pred = tool.graph_prior_prediction(S, W, [(0, 1)], delta[None, :], [(2, 1)], shrink=1.0)
        self.assertTrue(np.allclose(pred[0], delta * 0.5 / (0.5 + 1.0)))

    def test_demo_runs(self):
        out = tool.run_demo(3)["held_out_pairs_mean_squared_error"]
        self.assertEqual(len(out), 3)


if __name__ == "__main__":
    unittest.main()
