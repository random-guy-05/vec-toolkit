import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _rodrigues(k, a):
    k = np.asarray(k, float) / np.linalg.norm(k)
    K = tool.hat(k)
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


class TestMatrixPower(unittest.TestCase):
    def test_expm_closed_forms(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            k, a = rng.normal(size=3), rng.uniform(0.1, 3.0)
            self.assertTrue(np.allclose(tool.expm(tool.hat(k / np.linalg.norm(k)) * a), _rodrigues(k, a), atol=1e-12))
            d = rng.normal(size=3)
            self.assertTrue(np.allclose(tool.expm(np.diag(d)), np.diag(np.exp(d)), atol=1e-12))

    def test_power_laws(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            G = tool.generator(omega_deg=rng.uniform(5, 80), axis=rng.normal(size=3),
                               log_rates=rng.normal(0, 0.2, 3))
            A = tool.expm(G)
            for h in (0.5, 1.0, 2.0, 3.5):
                M, ok = tool.matrix_power(A, h)
                self.assertTrue(ok)
                self.assertTrue(np.allclose(M, tool.expm(h * G), atol=1e-9))
            Ma, _ = tool.matrix_power(A, 0.3)
            Mb, _ = tool.matrix_power(A, 1.4)
            self.assertTrue(np.allclose(Ma @ Mb, tool.matrix_power(A, 1.7)[0], atol=1e-9))

    def test_rotation_power_and_flags(self):
        R = _rodrigues([1, 2, 3], 0.9)
        self.assertTrue(np.allclose(tool.matrix_power(R, 2.5)[0], _rodrigues([1, 2, 3], 2.25), atol=1e-9))
        refl = np.diag([1.0, 1.0, -1.0])
        self.assertFalse(tool.matrix_power(refl, 0.5)[1])
        self.assertFalse(tool.matrix_power(_rodrigues([0, 0, 1], np.pi), 0.5)[1])  # half turn
        with self.assertRaises(ValueError):
            tool.polar_power(refl, 0.5)

    def test_polar_equals_matrix_power_when_commuting(self):
        A = _rodrigues([0, 0, 1], 0.6) @ np.diag([1.3, 1.3, 0.8])  # rotation about z, z-symmetric stretch
        for h in (0.5, 2.0, 3.0):
            self.assertTrue(np.allclose(tool.polar_power(A, h), tool.matrix_power(A, h)[0], atol=1e-9))
        B = _rodrigues([1, 0, 0], 0.6) @ np.diag([1.3, 1.0, 0.8])  # does not commute
        self.assertFalse(np.allclose(tool.polar_power(B, 2.0), tool.matrix_power(B, 2.0)[0], atol=1e-3))

    def test_straight_line_inflation_closed_form(self):
        rng = np.random.default_rng(0)
        P = rng.normal(size=(200, 3)) * [50, 50, 20]
        P -= P.mean(0)
        for th in (0.3, 0.8, 1.5):
            Q = P @ _rodrigues([0, 0, 1], th).T
            for h in (1.0, 2.0):
                L = tool.predict(P, Q, h, "linear_per_cell")
                ratio = np.linalg.norm(L[:, :2], axis=1) / np.linalg.norm(P[:, :2], axis=1)
                self.assertTrue(np.allclose(ratio, abs((1 + h) * np.exp(1j * th) - h), atol=1e-10))
                self.assertTrue(np.allclose(L[:, 2], P[:, 2], atol=1e-10))
                M = tool.predict(P, Q, h, "matrix_power")
                self.assertTrue(np.allclose(M, P @ _rodrigues([0, 0, 1], (1 + h) * th).T, atol=1e-8))

    def test_exact_on_constant_gradient_flow(self):
        G = tool.generator()
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X0 = tool.organ(rng, 300)
            X1, X2 = tool.trajectory(X0, 0.0, G), tool.trajectory(X0, 1.0, G)
            for h in (1.0, 2.0):
                T = tool.trajectory(X0, 1.0 + h, G)
                self.assertLess(np.abs(tool.predict(X1, X2, h, "matrix_power") - T).max(), 1e-7)
            T3 = tool.trajectory(X0, 3.0, G)
            self.assertGreater(np.abs(tool.predict(X1, X2, 2.0, "polar_power") - T3).max(), 1.0)

    def test_noisy_matrix_power_wins(self):
        for seed in range(3):
            res = tool.run_demo(seed)["extrapolation_vs_truth"]
            for h in ("h_1", "h_2"):
                r = {m: v["per_cell_rms_um"] for m, v in res[h].items()}
                self.assertEqual(min(r, key=r.get) in ("matrix_power", "polar_power"), True)
                self.assertLess(r["matrix_power"], 0.5 * r["linear_per_cell"])
            self.assertLess(res["h_2"]["matrix_power"]["gyration_rel_err"], res["h_2"]["polar_power"]["gyration_rel_err"])


if __name__ == "__main__":
    unittest.main()
