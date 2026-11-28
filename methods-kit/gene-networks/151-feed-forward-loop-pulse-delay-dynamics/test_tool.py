import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gn_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

DT = 0.001


class TestFeedForwardLoops(unittest.TestCase):
    def test_simple_regulation_is_exact(self):
        t, s = tool.step_signal(0.0, 10.0, 5.0, DT)
        _, z = tool.simulate(s, "simple", DT, alpha_z=0.7, beta_z=2.0)
        exact = 2.0 / 0.7 * (1 - np.exp(-0.7 * (t + DT)))
        self.assertLess(np.abs(z - exact).max(), 1e-10)

    def test_c1_and_on_delay_matches_closed_form(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            ay, by = rng.uniform(0.5, 2.0), rng.uniform(0.5, 2.0)
            k = rng.uniform(0.2, 0.8) * by / ay
            t, s = tool.step_signal(0.0, 20.0, 10.0, DT)
            _, z = tool.simulate(s, "c1_and", DT, alpha_y=ay, beta_y=by, k_yz=k)
            first = t[np.argmax(z > 0)]
            self.assertAlmostEqual(first, tool.threshold_crossing_time(ay, by, k), delta=3 * DT)

    def test_sign_sensitive_delays(self):
        t, s = tool.step_signal(1.0, 11.0, 21.0, DT)
        on = t < 11.0
        h = {}
        for kind in tool.KINDS:
            _, z = tool.simulate(s, kind, DT)
            h[kind] = (tool.half_time(t[on], z[on], 1.0), tool.half_time(t, z, 11.0))
        ln2 = np.log(2)
        self.assertAlmostEqual(h["simple"][0], ln2, delta=3 * DT)
        self.assertAlmostEqual(h["c1_and"][0], 2 * ln2, delta=3 * DT)   # delay only on the ON step
        self.assertAlmostEqual(h["c1_and"][1], ln2, delta=3 * DT)
        self.assertAlmostEqual(h["c1_or"][0], ln2, delta=3 * DT)        # delay only on the OFF step
        self.assertAlmostEqual(h["c1_or"][1], 2 * ln2, delta=3 * DT)
        self.assertLess(h["i1"][0], 0.5 * h["simple"][0])               # incoherent loop speeds the rise

    def test_i1_peak_and_steady_state_closed_form(self):
        for seed in range(5):
            rng = np.random.default_rng(10 + seed)
            ay, az = rng.uniform(0.5, 2), rng.uniform(0.5, 2)
            k = rng.uniform(0.2, 0.8) / ay
            t_rep = tool.threshold_crossing_time(ay, 1.0, k)
            # a pulse needs the repressed level below the level reached when Y cuts in
            leak = rng.uniform(0.05, 0.9) * (1 - np.exp(-az * t_rep))
            t, s = tool.step_signal(0.0, 30.0, 25.0, DT)
            _, z = tool.simulate(s, "i1", DT, alpha_y=ay, alpha_z=az, k_yz=k, i1_leak=leak)
            self.assertAlmostEqual(z.max(), (1 - np.exp(-az * t_rep)) / az, delta=3 * DT)
            self.assertAlmostEqual(z[-1], leak / az, delta=1e-3)

    def test_persistence_detection(self):
        durs = np.array([0.2, 0.4, 0.6, 0.8, 1.2, 2.0])
        sig = np.array([tool.step_signal(0.0, d, 5.0, DT)[1] for d in durs])
        _, z = tool.simulate(sig, "c1_and", DT)
        peaks = z.max(1)
        delay = tool.threshold_crossing_time(1.0, 1.0, 0.5)
        self.assertTrue(np.all(peaks[durs < delay - 2 * DT] == 0))
        self.assertTrue(np.all(peaks[durs > delay + 2 * DT] > 0))
        self.assertTrue(np.all(np.diff(peaks) >= 0))

    def test_spurious_pulse_fractions_match_exponential_closed_form(self):
        for seed in range(3):
            out = tool.run_demo(seed)["spurious_pulse_filtering"]
            sd = np.sqrt(0.25 / out["n_pulses"])
            self.assertLess(abs(out["fraction_responding_simple"] - out["expected_simple"]), 3.5 * sd)
            self.assertLess(abs(out["fraction_responding_c1_and"] - out["expected_c1_and"]), 3.5 * sd)
            self.assertLess(out["fraction_responding_c1_and"], 0.5 * out["fraction_responding_simple"])


if __name__ == "__main__":
    unittest.main()
