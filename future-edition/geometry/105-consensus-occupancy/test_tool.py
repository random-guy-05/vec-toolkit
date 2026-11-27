import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

AXES = np.array([300.0, 200.0, 150.0])


def _clouds(seed, K=6, n=4000):
    rng = np.random.default_rng(seed)
    return [tool.specimen(rng, n, AXES) for _ in range(K)]


class TestConsensusOccupancy(unittest.TestCase):
    def test_fill_fraction_closed_form(self):
        V = 4 / 3 * np.pi * AXES.prod()
        for seed in range(3):
            rng = np.random.default_rng(seed)
            for h in (12.0, 20.0, 30.0):
                X = tool.sample_ellipsoid(rng, 5000, AXES)
                grid = tool.make_grid([X], h)
                inner = tool.fully_inside_voxels(grid, AXES)
                obs = tool.occupancy(X, grid)[inner].mean()
                self.assertAlmostEqual(obs, tool.expected_fill_fraction(5000, V, h), delta=0.03)

    def test_masks_nest_and_bracket_specimens(self):
        for seed in range(3):
            clouds = _clouds(seed)
            grid = tool.make_grid(clouds, 25.0)
            freq = tool.occupancy_frequency(clouds, grid)
            prev = None
            for q in (1 / 6, 2 / 6, 0.5, 4 / 6, 5 / 6, 1.0):
                m = tool.consensus_mask(freq, q)
                if prev is not None:
                    self.assertFalse(np.any(m & ~prev))  # higher q -> subset
                prev = m
            union, inter = tool.consensus_mask(freq, 1 / 6), tool.consensus_mask(freq, 1.0)
            for c in clouds:
                o = tool.occupancy(c, grid)
                self.assertFalse(np.any(o & ~union))
                self.assertFalse(np.any(inter & ~o))

    def test_frequency_is_order_invariant(self):
        clouds = _clouds(4)
        grid = tool.make_grid(clouds, 25.0)
        a = tool.occupancy_frequency(clouds, grid)
        b = tool.occupancy_frequency(clouds[::-1], grid)
        self.assertTrue(np.array_equal(a, b))
        self.assertEqual(tool.dice(a > 0, a > 0), 1.0)

    def test_half_voxel_rule_tracks_regime(self):
        extent = np.vstack([1.35 * AXES, -1.35 * AXES])
        for seed in range(3):
            clouds = _clouds(10 + seed, K=8, n=6000)
            fixed_ok_both = {r: True for r in tool.RULES if r != "half_voxel_rule"}
            for h in (40.0, 15.0):
                res = tool.evaluate(clouds, AXES, h, 6000, extent)["consensus"]
                best = max(v["dice_vs_true_shape"] for v in res.values())
                self.assertGreater(res["half_voxel_rule"]["dice_vs_true_shape"], best - 0.03)
                for r in fixed_ok_both:
                    fixed_ok_both[r] &= res[r]["dice_vs_true_shape"] > best - 0.05
            self.assertFalse(any(fixed_ok_both.values()))  # no fixed q works at both sizes

    def test_threshold_levels(self):
        V = 4 / 3 * np.pi * AXES.prod()
        self.assertEqual(tool.half_voxel_threshold(6000, V, 40.0, 8), 1.0)
        q = tool.half_voxel_threshold(6000, V, 15.0, 8)
        self.assertAlmostEqual(q * 8, round(q * 8))
        self.assertLess(q, 0.5)


if __name__ == "__main__":
    unittest.main()
