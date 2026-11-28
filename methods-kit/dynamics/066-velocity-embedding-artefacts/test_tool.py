import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("dynamics_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestArrows(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(3)

    def _setup(self, seed, n=500, G=30, k=15):
        rng = np.random.default_rng(seed)
        x, v, t, E, W = tool.make_trajectory(n, G, rng)
        return rng, x, v, t, E, W, tool.knn_indices(x, k)

    def test_clean_velocity_points_along_trajectory_in_the_interior(self):
        for seed in range(4):
            rng, x, v, t, E, W, nn = self._setup(seed)
            al = tool.alignment(tool.embedding_arrows(x, v, E, nn), v @ W)
            inner = (t > 0.15) & (t < 0.85)
            self.assertGreater(al[inner].mean(), 0.8)

    def test_arrow_length_does_not_encode_speed(self):
        rng, x, v, t, E, W, nn = self._setup(1)
        a = tool.embedding_arrows(x, v, E, nn)
        b = tool.embedding_arrows(x, 40.0 * v, E, nn)
        np.testing.assert_allclose(a, b, atol=1e-10)

    def test_arrows_keep_their_length_at_the_last_cells(self):
        for seed in range(4):
            rng, x, v, t, E, W, nn = self._setup(seed)
            a = tool.embedding_arrows(x, v, E, nn)
            end = (t < 0.04) | (t > 0.96)
            inner = (t > 0.15) & (t < 0.85)
            ln = np.linalg.norm(a, axis=1)
            self.assertGreater(ln[end].mean(), 0.7 * ln[inner].mean())
            self.assertGreater(tool.alignment(a, v @ W)[end].mean(), 0.7)

    def test_noise_lowers_alignment_and_smoothing_helps_in_the_interior(self):
        for seed in range(3):
            rng, x, v, t, E, W, nn = self._setup(seed)
            inner = (t > 0.15) & (t < 0.85)
            rms = np.sqrt((v ** 2).mean())
            vn = v + rng.normal(0, 3 * rms, v.shape)
            c0 = tool.alignment(tool.embedding_arrows(x, v, E, nn), v @ W)[inner].mean()
            c1 = tool.alignment(tool.embedding_arrows(x, vn, E, nn), v @ W)[inner].mean()
            c2 = tool.alignment(tool.embedding_arrows(x, tool.smooth_velocity(vn, nn), E, nn), v @ W)[inner].mean()
            self.assertGreater(c0, c1)
            self.assertGreater(c2, c1)

    def test_pure_noise_gives_tidy_arrows_with_random_sign(self):
        for seed in range(4):
            rng, x, v, t, E, W, nn = self._setup(seed)
            inner = (t > 0.15) & (t < 0.85)
            rms = np.sqrt((v ** 2).mean())
            a = tool.embedding_arrows(x, rng.normal(0, rms, v.shape), E, nn)
            al = tool.alignment(a, v @ W)[inner]
            self.assertLess(abs(al.mean()), 0.12)       # no net direction
            self.assertGreater(np.abs(al).mean(), 0.8)  # but arrows lie along the trajectory
            self.assertGreater(np.linalg.norm(a, axis=1)[inner].mean(), 0.4)

    def test_smoothing_blurs_a_sink(self):
        diff = []
        for seed in range(6):
            rng, x, v, t, E, W, nn = self._setup(seed)
            rms = np.sqrt((v ** 2).mean())
            ts = (v @ W) * np.where(t < 0.5, 1.0, -1.0)[:, None]
            near = np.abs(t - 0.5) < 0.04
            vn = tool.sink_velocity(v, t) + rng.normal(0, rms, v.shape)
            raw = tool.alignment(tool.embedding_arrows(x, vn, E, nn), ts)[near].mean()
            sm = tool.alignment(tool.embedding_arrows(x, tool.smooth_velocity(vn, nn), E, nn), ts)[near].mean()
            diff.append(raw - sm)
        self.assertGreater(np.mean(diff), 0.03)

    def test_uniform_softmax_gives_zero_arrow(self):
        rng, x, v, t, E, W, nn = self._setup(0)
        a = tool.embedding_arrows(x, v, E, nn, scale=0.0)
        np.testing.assert_allclose(a, 0.0, atol=1e-12)

if __name__ == "__main__":
    unittest.main()
