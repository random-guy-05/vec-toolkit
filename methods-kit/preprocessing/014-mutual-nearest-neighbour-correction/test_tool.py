import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def brute_pairs(A, B, k):
    D = ((A[:, None, :] - B[None, :, :]) ** 2).sum(2)
    out = []
    for i in range(len(A)):
        for j in range(len(B)):
            if (D[i] < D[i, j]).sum() < k and (D[:, j] < D[i, j]).sum() < k:
                out.append((i, j))
    return np.array(out, int)


class TestMNN(unittest.TestCase):
    def test_pairs_match_brute_force(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            A, B = rng.normal(size=(40, 5)), rng.normal(0.3, 1, size=(35, 5))
            for k in (1, 3, 7):
                got = tool.find_mnn_pairs(A, B, k)
                self.assertTrue(np.array_equal(got, brute_pairs(A, B, k)))

    def test_constant_shift_is_mostly_recovered_and_edge_bias_falls_with_k(self):
        for seed in range(5):
            A, B, B_true, t1, t2, _ = tool.simulate(seed, unique_type=False, effect_slope=0.0)
            b0 = (B - B_true)[0]
            _, _, corr = tool.mnn_correct(A, B, sigma=5.0)
            self.assertLess(np.linalg.norm(corr + b0, axis=1).mean(), 0.2 * np.linalg.norm(b0))
            fr = [tool.shift_recovered(seed, k) for k in (5, 20, 50)]
            self.assertTrue(0.6 < fr[0] < fr[1] < fr[2] < 1.0)

    def test_mean_shift_error_is_the_composition_term(self):
        for seed in range(5):
            A, B, B_true, t1, t2, centres = tool.simulate(seed, unique_type=False, effect_slope=0.0)
            off = (tool.mean_centre_correct(A, B) - B_true).mean(0)
            p1 = np.bincount(t1, minlength=4) / len(t1)
            p2 = np.bincount(t2, minlength=4) / len(t2)
            pred = (p1 - p2) @ centres
            self.assertLess(np.linalg.norm(off - pred), 0.35)         # only sampling noise of the means remains
            Bc, _, _ = tool.mnn_correct(A, B, sigma=5.0)
            self.assertLess(tool.rms_error(Bc, B_true), 0.3 * tool.rms_error(tool.mean_centre_correct(A, B), B_true))

    def test_pairs_join_same_type_and_skip_unique_type(self):
        for seed in range(4):
            A, B, B_true, t1, t2, _ = tool.simulate(seed)
            P = tool.find_mnn_pairs(A, B, 20)
            self.assertGreater((t1[P[:, 0]] == t2[P[:, 1]]).mean(), 0.98)
            self.assertLess((t2[P[:, 1]] == 3).mean(), 0.02)

    def test_varying_shift_beats_uncorrected(self):
        for seed in range(4):
            A, B, B_true, t1, t2, _ = tool.simulate(seed)
            Bc, _, _ = tool.mnn_correct(A, B, sigma=5.0)
            shared = t2 < 3
            self.assertLess(tool.rms_error(Bc, B_true, shared), 0.35 * tool.rms_error(B, B_true, shared))

    def test_rigid_motion_equivariance(self):
        for seed in range(3):
            A, B, *_ = tool.simulate(seed, n1=200, n2=200)
            rng = np.random.default_rng(100 + seed)
            Q, _ = np.linalg.qr(rng.normal(size=(A.shape[1],) * 2))
            c = rng.normal(0, 5, A.shape[1])
            Bc, _, _ = tool.mnn_correct(A, B, sigma=5.0)
            Bc2, _, _ = tool.mnn_correct(A @ Q + c, B @ Q + c, sigma=5.0)
            self.assertTrue(np.allclose(Bc @ Q + c, Bc2, atol=1e-8))

    def test_cosine_normalise(self):
        Y = np.random.default_rng(0).normal(size=(10, 4))
        self.assertTrue(np.allclose(np.linalg.norm(tool.cosine_normalise(3 * Y), axis=1), 1))

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertGreater(out["mnn_pairs"], 0)


if __name__ == "__main__":
    unittest.main()
