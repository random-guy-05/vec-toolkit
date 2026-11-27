import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestScale(unittest.TestCase):
    def test_equivariance(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X = tool.ellipsoid(rng, 800, (3, 2, 1))
            q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
            Y = 2.5 * X @ q.T + rng.normal(0, 10, 3)
            for name, f in tool.ESTIMATORS.items():
                if name == "bbox_diagonal":
                    continue  # bbox is not rotation invariant, only scale equivariant
                self.assertAlmostEqual(f(Y) / f(X), 2.5, places=5, msg=name)
            self.assertAlmostEqual(tool.bbox_diagonal(2.5 * X + 3) / tool.bbox_diagonal(X), 2.5, places=9)

    def test_ball_closed_forms(self):
        for seed in range(2):
            B = tool.ellipsoid(np.random.default_rng(seed), 60000, (1, 1, 1))
            for k, v in tool.BALL_CLOSED_FORM.items():
                self.assertAlmostEqual(tool.ESTIMATORS[k](B), v, delta=0.01 * v, msg=k)

    def test_robustness_ordering(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            X = tool.ellipsoid(rng, 3000, (300, 200, 150))
            t = tool.stress_table(X, rng, n_sub=10)
            self.assertGreater(t["rms_radius"]["bias_5pct_debris"], 0.3)
            self.assertLess(abs(t["median_radius"]["bias_5pct_debris"]), 0.06)
            self.assertLess(abs(t["trimmed_rms_radius_90"]["bias_5pct_debris"]), 0.06)
            self.assertGreater(t["bbox_diagonal"]["bias_one_far_cell"], 1.0)
            self.assertLess(abs(t["median_radius"]["bias_one_far_cell"]), 0.005)

    def test_geometric_median_robust(self):
        rng = np.random.default_rng(4)
        X = rng.normal(size=(500, 3))
        X[:50] += 1000
        self.assertLess(np.linalg.norm(tool.geometric_median(X)), 0.5)


if __name__ == "__main__":
    unittest.main()
