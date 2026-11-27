import importlib.util
import pathlib
import sys
import tempfile
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_173", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_173"] = tool
_s.loader.exec_module(tool)


def perturbed(j):
    steps = tool.pipeline()
    name, fn = steps[j]
    steps[j] = (name, lambda x, s, fn=fn: fn(x, s) + (1 if name == "to_counts" else 0.25))
    return steps


class TestReplay(unittest.TestCase):
    def test_stepwise_isolates_each_perturbed_step(self):
        for seed in (0, 7, 11):
            rng = np.random.default_rng(seed)
            x0 = rng.poisson(3.0, (200, 30)).astype(np.float64) + 1
            with tempfile.TemporaryDirectory() as t:
                store = pathlib.Path(t)
                rec = tool.record(tool.pipeline(), x0, seed, store)
                self.assertIsNone(tool.first_divergence(tool.replay_stepwise(tool.pipeline(), seed, store, rec)))
                self.assertIsNone(tool.first_divergence(tool.replay_end_to_end(tool.pipeline(), seed, store, rec)))
                for j in range(len(rec)):
                    sw = tool.replay_stepwise(perturbed(j), seed, store, rec)
                    self.assertEqual([r["step"] for r in sw if not r["reproduces"]], [j], (seed, j))
                    e2e = tool.replay_end_to_end(perturbed(j), seed, store, rec)
                    self.assertEqual(tool.first_divergence(e2e), j)

    def test_demo_float32_change(self):
        for seed in (1, 7):
            d = tool.demo(seed)
            self.assertIsNone(d["unchanged_pipeline_first_divergence"])
            self.assertEqual(d["stepwise"]["divergent_steps"], ["project"])
            self.assertEqual(d["end_to_end"]["first_divergence"], 1)
            self.assertGreaterEqual(len(d["end_to_end"]["divergent_steps"]), len(d["stepwise"]["divergent_steps"]))


if __name__ == "__main__":
    unittest.main()
