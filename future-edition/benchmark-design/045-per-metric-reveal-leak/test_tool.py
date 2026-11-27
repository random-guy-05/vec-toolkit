import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("bd045_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestReveal(unittest.TestCase):
    def test_per_metric_exact_at_q_plus_1(self):
        for s in range(5):
            r = tool.run_demo(s)["recovery_rmse"]["k=6"]
            self.assertLess(r["per_metric_reveal"], 1e-8)
            self.assertGreater(r["aggregate_reveal"], 0.1)

    def test_aggregate_exact_at_p_plus_1(self):
        for s in range(5):
            r = tool.run_demo(s)["recovery_rmse"]["k=21"]
            self.assertLess(r["aggregate_reveal"], 1e-8)

    def test_linearisation_identity(self):
        rng = np.random.default_rng(0)
        t = rng.normal(size=3); X = rng.normal(size=(4, 3))
        s = np.array([tool.metric_scores(x, t, 1)[0] for x in X])
        np.testing.assert_allclose(tool.recover_block(X, s), t, atol=1e-9)


if __name__ == "__main__":
    unittest.main()
