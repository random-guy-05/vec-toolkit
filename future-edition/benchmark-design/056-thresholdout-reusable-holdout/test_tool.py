import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("bd056_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestThresholdout(unittest.TestCase):
    def test_naive_overfits_thresholdout_does_not(self):
        for s in range(3):
            r = tool.run_demo(s, reps=8)
            self.assertGreater(r["naive"]["holdout_minus_fresh"], 0.06)
            self.assertLess(abs(r["thresholdout"]["holdout_minus_fresh"]), 0.5 * r["naive"]["holdout_minus_fresh"])
            self.assertLess(abs(r["naive"]["fresh_data_acc"] - 0.5), 0.04)

    def test_returns_train_value_when_close(self):
        rng = np.random.default_rng(0)
        D = rng.normal(size=(500, 2))
        th = tool.Thresholdout(D, D + 1e-9, threshold=0.5, sigma=1e-4, rng=rng)
        v = th.query(lambda X: X[:, 0])
        self.assertEqual(v, float(D[:, 0].mean()))
        self.assertEqual(th.overfit_detections, 0)


if __name__ == "__main__":
    unittest.main()
