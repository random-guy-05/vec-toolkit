import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("pm_127_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _err(seed, fn, noise=0.3, ridge=1.0, k=5):
    rng = np.random.default_rng(seed)
    E, F, _ = tool.simulate(rng, feature_noise=fn, noise=noise)
    tr, te = np.arange(90), np.arange(90, 120)
    m = tool.fit(E[:, tr], F[tr], k=k, ridge=ridge)
    return tool.rel_error(tool.predict(m, F[te]), E[:, te], tool.mean_baseline(E[:, tr], 30))


class TestLinearEmbedding(unittest.TestCase):
    def test_noiseless_low_rank_is_recovered(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            E, F, _ = tool.simulate(rng, noise=0.0, feature_noise=0.0)
            tr, te = np.arange(90), np.arange(90, 120)
            m = tool.fit(E[:, tr], F[tr], k=5, ridge=1e-8)
            P = tool.predict(m, F[te])
            self.assertLess(np.abs(P - E[:, te]).max(), 1e-5)

    def test_beats_mean_baseline_with_informative_features(self):
        self.assertLess(np.mean([_err(s, 0.3) for s in range(6)]), 0.15)

    def test_error_grows_with_feature_noise(self):
        e = [np.mean([_err(s, fn) for s in range(6)]) for fn in (0.0, 1.0, 3.0)]
        self.assertLess(e[0], e[1])
        self.assertLess(e[1], e[2])

    def test_uninformative_features_do_not_beat_mean(self):
        self.assertGreater(np.mean([_err(s, 1e4, ridge=1.0) for s in range(6)]), 0.9)

    def test_training_columns_are_fitted_in_the_subspace(self):
        rng = np.random.default_rng(1)
        E, F, _ = tool.simulate(rng, noise=0.0, feature_noise=0.0)
        m = tool.fit(E, F, k=5, ridge=1e-8)
        self.assertLess(np.abs(tool.predict(m, F) - E).max(), 1e-5)
        self.assertTrue(np.allclose(m["G"].T @ m["G"], np.eye(5), atol=1e-10))


if __name__ == "__main__":
    unittest.main()
