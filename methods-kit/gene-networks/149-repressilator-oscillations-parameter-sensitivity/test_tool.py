import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gn_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _numeric_jacobian(x, alpha, n, h=1e-6):
    J = np.zeros((3, 3))
    for j in range(3):
        d = np.zeros(3)
        d[j] = h
        J[:, j] = (tool.rhs(x + d, alpha, n) - tool.rhs(x - d, alpha, n)) / (2 * h)
    return J


class TestRepressilator(unittest.TestCase):
    def test_eigenvalues_match_numerical_jacobian(self):
        for alpha, n in ((5.0, 3.0), (20.0, 4.0), (3.0, 2.0)):
            x = np.full(3, tool.symmetric_fixed_point(alpha, n))
            self.assertLess(np.abs(tool.rhs(x, alpha, n)).max(), 1e-12)
            num = np.sort_complex(np.linalg.eigvals(_numeric_jacobian(x, alpha, n)))
            ana = np.sort_complex(tool.eigenvalues_symmetric(alpha, n))
            self.assertLess(np.abs(num - ana).max(), 1e-6)

    def test_hopf_closed_form(self):
        self.assertAlmostEqual(tool.hopf_alpha(3.0), 3 * 2 ** (1 / 3), places=12)
        for n in (3.0, 4.0, 6.0):
            ac = tool.hopf_alpha(n)
            self.assertAlmostEqual(max(tool.eigenvalues_symmetric(ac, n).real), 0.0, places=9)
            self.assertLess(max(tool.eigenvalues_symmetric(0.9 * ac, n).real), 0)
            self.assertGreater(max(tool.eigenvalues_symmetric(1.1 * ac, n).real), 0)
        self.assertIsNone(tool.hopf_alpha(2.0))

    def test_simulation_decays_below_and_oscillates_above_threshold(self):
        for n in (3.0, 4.0, 6.0):
            ac = tool.hopf_alpha(n)
            self.assertEqual(tool.measure(0.8 * ac, n, t_end=300.0)[0], 0.0)
            amp, per = tool.measure(1.5 * ac, n, t_end=300.0)
            self.assertGreater(amp, 0.1)
            self.assertIsNotNone(per)

    def test_hill_coefficient_two_never_oscillates(self):
        # With n = 2 the loop gain stays below 2, so the complex pair keeps a negative real part
        # (it approaches 0 as alpha grows, so the decay is slow but always present).
        for alpha in (2.0, 10.0, 80.0):
            self.assertLess(max(tool.eigenvalues_symmetric(alpha, 2.0).real), 0.0)
            x_star = tool.symmetric_fixed_point(alpha, 2.0)
            amp = tool.measure(alpha, 2.0, t_end=300.0)[0]
            self.assertLess(amp, 0.01 * 0.2 * x_star)   # far below the initial 20% kick

    def test_period_near_onset_matches_linear_theory(self):
        n = 3.0
        amp, per = tool.measure(1.08 * tool.hopf_alpha(n), n, t_end=900.0)
        self.assertAlmostEqual(per, tool.hopf_period(n), delta=0.06 * tool.hopf_period(n))

    def test_amplitude_grows_with_alpha_and_phases_are_thirds(self):
        n = 3.0
        ac = tool.hopf_alpha(n)
        amps = [tool.measure(m * ac, n, t_end=300.0)[0] for m in (1.5, 2.0, 3.0, 5.0)]
        self.assertTrue(np.all(np.diff(amps) > 0))
        lags = sorted(tool.peak_phases(1.5 * ac, n))
        self.assertAlmostEqual(lags[0], 1 / 3, delta=0.02)
        self.assertAlmostEqual(lags[1], 2 / 3, delta=0.02)


if __name__ == "__main__":
    unittest.main()
