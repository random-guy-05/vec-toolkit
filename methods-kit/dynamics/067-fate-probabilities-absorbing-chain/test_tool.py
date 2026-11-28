import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("dynamics_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestAbsorbing(unittest.TestCase):
    def test_gamblers_ruin_closed_form(self):
        for up in (0.3, 0.5, 0.65):
            N = 12
            B, steps = tool.absorption(tool.gamblers_ruin_chain(N, up), [np.array([0]), np.array([N])])
            q = (1 - up) / up
            for i in range(1, N):
                exact = i / N if abs(up - 0.5) < 1e-12 else (1 - q ** i) / (1 - q ** N)
                self.assertAlmostEqual(B[i, 1], exact, places=10)
                # expected duration (fair case): i (N - i)
                if abs(up - 0.5) < 1e-12:
                    self.assertAlmostEqual(steps[i], i * (N - i), places=8)

    def _setup(self, seed):
        rng = np.random.default_rng(seed)
        X, tau, arm = tool.y_cloud(300, rng)
        nn, p = tool.forward_transitions(X, tau)
        groups = [np.flatnonzero((arm == a) & (tau > 1.9)) for a in (0, 1)]
        return rng, X, tau, arm, nn, p, groups

    def test_probabilities_are_valid(self):
        for seed in range(3):
            rng, X, tau, arm, nn, p, groups = self._setup(seed)
            np.testing.assert_allclose(p.sum(1), 1.0, atol=1e-12)
            B, N = tool.absorption(tool.dense_matrix(nn, p), groups)
            np.testing.assert_allclose(B.sum(1), 1.0, atol=1e-8)
            self.assertTrue(np.all(B > -1e-10))
            self.assertTrue(np.all(N >= 0))

    def test_matches_monte_carlo(self):
        for seed in range(3):
            rng, X, tau, arm, nn, p, groups = self._setup(seed)
            B, _ = tool.absorption(tool.dense_matrix(nn, p), groups)
            pick = rng.choice(np.flatnonzero(tau < 1.7), 5, replace=False)
            mc = tool.monte_carlo(nn, p, groups, pick, 2500, rng)
            self.assertLess(np.max(np.abs(mc - B[pick])), 0.05)

    def test_symmetric_stem_and_committed_arms(self):
        stem_p = []
        for seed in range(8):
            rng, X, tau, arm, nn, p, groups = self._setup(seed)
            B, _ = tool.absorption(tool.dense_matrix(nn, p), groups)
            stem = (arm == -1) & (tau < 0.2)
            stem_p.append(B[stem, 0].mean())
            late0 = (arm == 0) & (tau > 1.6)
            late1 = (arm == 1) & (tau > 1.6)
            self.assertGreater(B[late0, 0].mean(), 0.85)
            self.assertGreater(B[late1, 1].mean(), 0.85)
            early = (arm == 0) & (tau < 1.3)
            self.assertLessEqual(B[early, 0].mean(), B[late0, 0].mean() + 1e-9)
        # one sample of a symmetric Y can lean to one side; the average over samples does not
        self.assertAlmostEqual(np.mean(stem_p), 0.5, delta=0.15)
        self.assertGreater(np.std(stem_p), 0.05)

    def test_absorbing_cells_keep_their_own_fate(self):
        rng, X, tau, arm, nn, p, groups = self._setup(1)
        B, N = tool.absorption(tool.dense_matrix(nn, p), groups)
        self.assertTrue(np.all(B[groups[0], 0] == 1.0) and np.all(B[groups[1], 1] == 1.0))
        self.assertTrue(np.all(N[np.concatenate(groups)] == 0))

if __name__ == "__main__":
    unittest.main()
