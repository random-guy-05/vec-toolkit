import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestTaskAnatomy(unittest.TestCase):
    def test_classification(self):
        tr = [7.0, 7.5, 8.0, 8.5]
        self.assertEqual(tool.classify_target(tr, 7.75)["kind"], "interpolation")
        self.assertAlmostEqual(tool.classify_target(tr, 7.75)["horizon"], 0.25)
        self.assertEqual(tool.classify_target(tr, 7.75)["bracket"], [7.5, 8.0])
        self.assertEqual(tool.classify_target(tr, 9.0)["kind"], "extrapolation_forward")
        self.assertAlmostEqual(tool.classify_target(tr, 9.0)["horizon"], 0.5)
        self.assertEqual(tool.classify_target(tr, 6.5)["kind"], "extrapolation_backward")
        self.assertEqual(tool.classify_target(tr, 8.0)["kind"], "seen_stage")

    def test_splits_never_contain_held_stage_and_match_kind(self):
        rng = np.random.default_rng(0)
        for _ in range(200):
            tr = sorted(set(np.round(rng.uniform(6, 10, rng.integers(3, 7)) * 4) / 4))
            if len(tr) < 3:
                continue
            for target in (float(np.mean(tr[:2])) if tr[0] != tr[1] else None, tr[-1] + 0.5, tr[0] - 0.5):
                if target is None or target in tr:
                    continue
                kind = tool.classify_target(tr, target)["kind"]
                for sp in tool.mimic_splits(tr, target):
                    self.assertNotIn(sp["held_out"], sp["train"])
                    self.assertEqual(tool.classify_target(sp["train"], sp["held_out"])["kind"], kind)
                    self.assertGreater(sp["horizon"], 0)

    def test_toy_tasks_shapes_consistent(self):
        for s in range(4):
            r = tool.run(s)
            t2 = r["tasks"][1]
            for v in t2["given"].values():
                nx = v["X"].split(" x ")
                nxyz = v["xyz"].split(" x ")
                self.assertEqual(nx[0], nxyz[0])
                self.assertEqual(nxyz[1], "3")
            self.assertEqual(r["tasks"][0]["classification"]["kind"], "extrapolation_forward")
            self.assertEqual(r["tasks"][1]["classification"]["kind"], "interpolation")
            self.assertEqual(r["tasks"][2]["classification"]["kind"], "perturbation_transfer")


if __name__ == "__main__":
    unittest.main()
