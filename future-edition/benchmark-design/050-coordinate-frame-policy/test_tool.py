import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("bd050_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestFrame(unittest.TestCase):
    def setUp(self):
        self.runs = [tool.run_demo(s, n=400)["cases"] for s in range(4)]

    def test_alignment_removes_rigid_frame(self):
        for c in self.runs:
            base = c["same_frame"]["aligned_chamfer"]
            for k in ("translated", "rotated", "rotated_translated"):
                self.assertLess(c[k]["aligned_chamfer"], base * 1.15 + 0.01)
                self.assertGreater(c[k]["raw_chamfer"], 3 * c[k]["aligned_chamfer"])

    def test_mirror_and_scale_stay_wrong(self):
        for c in self.runs:
            base = c["same_frame"]["aligned_chamfer"]
            self.assertGreater(c["mirrored"]["aligned_chamfer"], 1.4 * base)
            self.assertGreater(c["rotated_mirrored"]["aligned_chamfer"], 1.4 * base)
            self.assertGreater(c["units_x1.5"]["aligned_chamfer"], 1.4 * base)

    def test_kabsch_proper(self):
        rng = np.random.default_rng(0)
        p = rng.normal(size=(50, 3)); R = tool.random_rotation(rng)
        Rh = tool.kabsch(p, p @ R)
        np.testing.assert_allclose(Rh, R, atol=1e-9)
        self.assertAlmostEqual(np.linalg.det(Rh), 1.0, places=9)


if __name__ == "__main__":
    unittest.main()
