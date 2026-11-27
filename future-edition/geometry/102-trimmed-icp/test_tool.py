import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestICP(unittest.TestCase):
    def test_history_monotone(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            dst = tool.heart_like(rng, 600)
            src = tool.heart_like(rng, 500) @ tool.rotvec_to_matrix(rng.normal(size=3) * 0.3).T
            for trim in (1.0, 0.7):
                h = tool.icp(src, dst, trim=trim)["history"]
                self.assertTrue(np.all(np.diff(h) <= 1e-9 * max(h)), (seed, trim))

    def test_exact_copy_recovered(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            dst = tool.heart_like(rng, 400)
            R = tool.rotvec_to_matrix(rng.normal(size=3) * 0.1)
            src = (dst - 5.0) @ R.T
            res = tool.icp(src, dst, max_iter=100)
            self.assertLess(res["rmse"], 1e-6)
            self.assertLess(tool.rotation_angle_deg(res["R"] @ R), 1e-6)

    def test_cube_group(self):
        G = tool.cube_group()
        self.assertEqual(len(G), 24)
        for M in G:
            self.assertAlmostEqual(np.linalg.det(M), 1.0)

    def test_demo_mechanisms(self):
        # empirical mechanism check on two seeds (about 4 s each)
        for seed in (0, 1):
            out = tool.run_demo(seed, n=1600)
            A = out["A_full_vs_full"]
            # single start from >= 90 degrees away lands in a wrong basin; multi-start fixes it
            self.assertLess(A["multi_start_rotation_error_deg"], 10.0)
            self.assertGreater(A["single_start_rotation_error_deg"], 30.0)
            # trimming removes the debris pull
            self.assertLess(out["B_15pct_debris_trimmed_0.85"]["multi_start_rotation_error_deg"],
                            out["B_15pct_debris_untrimmed"]["multi_start_rotation_error_deg"])
            # identified pose: runner-up clearly worse; cropped solid: runner-up close
            self.assertGreater(A["runner_up_rmse_ratio"], 1.25)
            self.assertLess(out["C_cropped_75pct_vs_full"]["runner_up_rmse_ratio"], A["runner_up_rmse_ratio"])


if __name__ == "__main__":
    unittest.main()
