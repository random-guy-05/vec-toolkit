import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("devmodels_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestClockWavefront(unittest.TestCase):
    def test_length_is_period_times_speed(self):
        for seed in range(6):
            rng = np.random.default_rng(seed)
            T, v = rng.uniform(15, 120), rng.uniform(0.5, 4.0)
            dx = 0.1
            n = int(12 * v * T / dx)
            f = tool.simulate_frozen_phases(rng, n, dx, T, v)
            L = tool.segment_lengths(f, dx)
            self.assertAlmostEqual(L.mean() / (v * T), 1.0, delta=0.01)
            self.assertLess(L.std() / (v * T), 0.01)                # equal-sized segments

    def test_scaling_laws(self):
        rng = np.random.default_rng(0)
        base = None
        for T, v in ((30.0, 2.0), (30.0, 4.0), (15.0, 2.0), (60.0, 1.0)):
            f = tool.simulate_frozen_phases(rng, 3000, 0.2, T, v)
            m = tool.segment_lengths(f, 0.2).mean()
            if base is None:
                base = m
            self.assertAlmostEqual(m / base, v * T / 60.0, delta=0.01)
        self.assertEqual(tool.predicted_somite_length(30, 2), 60)

    def test_frozen_phase_is_linear_in_position(self):
        rng = np.random.default_rng(1)
        T, v, c, dx = 30.0, 2.0, -12.0, 0.5
        n = 600
        f = tool.simulate_frozen_phases(rng, n, dx, T, v, c=c)
        x = np.arange(n) * dx
        expected = x * (1.0 / v - 1.0 / c) / T
        # the front is detected on a time grid of dt = T / 400, i.e. at most dt / T = 1/400 cycle late
        self.assertLess(np.max(np.abs(f - expected)), 1.5 / 400)
        self.assertGreaterEqual(np.min(f - expected), -1e-9)

    def test_phase_wave_doppler_correction(self):
        rng = np.random.default_rng(2)
        T, v = 30.0, 2.0
        lens = {}
        for c in (None, 10.0, -10.0, 40.0, -40.0):
            f = tool.simulate_frozen_phases(rng, 4000, 0.25, T, v, c=c)
            lens[c] = tool.segment_lengths(f, 0.25).mean()
            self.assertAlmostEqual(lens[c] / tool.predicted_somite_length(T, v, c), 1.0, delta=0.01)
        self.assertGreater(lens[10.0], lens[None])        # wave travelling with the front lengthens segments
        self.assertLess(lens[-10.0], lens[None])          # wave against the front shortens them
        self.assertLess(abs(lens[40.0] - lens[None]), abs(lens[10.0] - lens[None]))

    def test_uncoupled_period_noise_makes_boundaries_ragged(self):
        T, v, dx, n = 30.0, 2.0, 0.25, 2400
        found = []
        for sd in (0.0, 0.005, 0.02):
            counts = [len(tool.segment_edges(tool.simulate_frozen_phases(np.random.default_rng(s), n, dx, T, v, sd_period=sd, dt=T / 100), dx))
                      for s in range(4)]
            found.append(np.mean(counts))
        self.assertEqual(found[0], 9)
        self.assertGreater(found[1], 3 * found[0])
        self.assertGreater(found[2], found[1])

    def test_time_step_changes_edges_by_at_most_v_dt(self):
        T, v, dx, n = 30.0, 2.0, 0.25, 1200
        rng = np.random.default_rng(0)
        e1 = tool.segment_edges(tool.simulate_frozen_phases(rng, n, dx, T, v, dt=T / 100), dx)
        e2 = tool.segment_edges(tool.simulate_frozen_phases(rng, n, dx, T, v, dt=T / 800), dx)
        self.assertEqual(len(e1), len(e2))
        self.assertLessEqual(np.max(np.abs(e1 - e2)), v * T / 100 + dx)

    def test_demo_runs(self):
        self.assertEqual(tool.run_demo(1)["item"], "164-clock-and-wavefront-somites")


if __name__ == "__main__":
    unittest.main()
