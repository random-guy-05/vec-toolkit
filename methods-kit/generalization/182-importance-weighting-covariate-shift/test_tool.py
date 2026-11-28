import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _data(seed, ns=1500, nt=1500):
    rng = np.random.default_rng(seed)
    return rng.normal(0, 1, (ns, 1)), rng.normal(1.0, 0.6, (nt, 1)), rng


class TestImportanceWeighting(unittest.TestCase):
    def test_weights_track_true_ratio(self):
        for seed in range(5):
            xs, xt, _ = _data(seed)
            w = tool.density_ratio(xs, xt)
            tw = tool.true_gaussian_ratio(xs[:, 0], 0, 1, 1.0, 0.6)
            self.assertGreater(np.corrcoef(np.log(w), np.log(tw))[0, 1], 0.97)
            self.assertAlmostEqual(w.mean(), 1.0, places=9)

    def test_weighted_source_matches_target_moments(self):
        for seed in range(5):
            xs, xt, _ = _data(seed, 3000, 3000)
            w = tool.density_ratio(xs, xt)
            m = np.sum(w * xs[:, 0]) / w.sum()
            self.assertAlmostEqual(m, xt.mean(), delta=0.15)
            v = np.sum(w * (xs[:, 0] - m) ** 2) / w.sum()
            self.assertAlmostEqual(v, xt.var(), delta=0.12)

    def test_no_shift_gives_flat_weights(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            w = tool.density_ratio(rng.normal(size=(1500, 1)), rng.normal(size=(1500, 1)))
            self.assertLess(w.std(), 0.2)

    def test_weighting_helps_misspecified_model(self):
        wins = 0
        for seed in range(10):
            xs, xt, rng = _data(seed)
            ys = tool._f(xs[:, 0]) + rng.normal(0, 0.1, len(xs))
            yt = tool._f(xt[:, 0]) + rng.normal(0, 0.1, len(xt))
            b0, c0 = tool.weighted_ridge(xs, ys)
            b1, c1 = tool.weighted_ridge(xs, ys, tool.density_ratio(xs, xt))
            wins += np.mean((b1 + xt @ c1 - yt) ** 2) < np.mean((b0 + xt @ c0 - yt) ** 2)
        self.assertGreaterEqual(wins, 9)

    def test_ess_reduced_by_shift(self):
        xs, xt, _ = _data(1)
        self.assertLess(tool.effective_sample_size(tool.density_ratio(xs, xt)), 0.8 * len(xs))
        self.assertAlmostEqual(tool.effective_sample_size(np.ones(50)), 50.0)

    def test_weighted_ridge_exact_on_linear_data(self):
        rng = np.random.default_rng(0)
        X = rng.normal(size=(200, 3))
        y = 2.0 + X @ np.array([1.0, -2.0, 0.5])
        b, c = tool.weighted_ridge(X, y, rng.random(200) + 0.1)
        self.assertAlmostEqual(b, 2.0, places=6)
        self.assertTrue(np.allclose(c, [1.0, -2.0, 0.5], atol=1e-5))

    def test_clip_bounds_weights(self):
        xs, xt, _ = _data(2)
        w = tool.density_ratio(xs, xt)
        wc = tool.density_ratio(xs, xt, clip=3.0)
        self.assertAlmostEqual(wc.mean(), 1.0, places=9)
        # clipping trades a little bias for a larger effective sample size
        self.assertLess(wc.max() / wc.min(), w.max() / w.min())
        self.assertGreater(tool.effective_sample_size(wc), tool.effective_sample_size(w))


if __name__ == "__main__":
    unittest.main()
