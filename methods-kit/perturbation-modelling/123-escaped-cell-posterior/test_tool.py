import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("pm_123_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _run(seed, **kw):
    rng = np.random.default_rng(seed)
    X, g, resp, delta = tool.simulate(rng, **kw)
    Z = tool.pca_scores(X[:, :20], 2)
    post, pi, s = tool.classify_responders(X, Z, ~g, g)
    return X, g, resp, post, pi


class TestEscape(unittest.TestCase):
    def test_escape_fraction_and_auc(self):
        for seed in range(4):
            X, g, resp, post, pi = _run(seed, escape=0.3)
            self.assertAlmostEqual(1 - pi, 1 - resp[g].mean(), delta=0.07)
            self.assertGreater(tool.auc(post[g], resp[g]), 0.95)

    def test_no_escape_gives_high_responder_fraction(self):
        for seed in range(3):
            X, g, resp, post, pi = _run(seed, escape=0.0)
            self.assertGreater(pi, 0.9)

    def test_all_escaped_gives_low_responder_fraction(self):
        for seed in range(3):
            X, g, resp, post, pi = _run(seed, escape=1.0)
            self.assertLess(pi, 0.25)

    def test_responder_subset_removes_dilution(self):
        X, g, resp, post, pi = _run(2, escape=0.4, effect=1.0)
        ctrl = ~g
        base = X[ctrl][:, 20:].mean(0)
        amp_all = np.abs(X[g][:, 20:].mean(0) - base).mean()
        amp_resp = np.abs(X[g & (np.nan_to_num(post) > 0.5)][:, 20:].mean(0) - base).mean()
        self.assertLess(amp_all, 0.7)
        self.assertGreater(amp_resp, 0.85)

    def test_control_neighbour_mean_excludes_self(self):
        rng = np.random.default_rng(0)
        X = rng.normal(size=(30, 3))
        Z = X.copy()
        ctrl = np.ones(30, bool)
        m = tool.control_neighbour_mean(X, Z, ctrl, k=1)
        d = np.linalg.norm(X[:, None] - X[None], axis=2)
        np.fill_diagonal(d, np.inf)
        self.assertTrue(np.allclose(m, X[d.argmin(1)]))

    def test_auc_known_value(self):
        self.assertAlmostEqual(tool.auc(np.array([1, 2, 3, 4.0]), np.array([0, 0, 1, 1], bool)), 1.0)
        self.assertAlmostEqual(tool.auc(np.array([4, 3, 2, 1.0]), np.array([0, 0, 1, 1], bool)), 0.0)


if __name__ == "__main__":
    unittest.main()
