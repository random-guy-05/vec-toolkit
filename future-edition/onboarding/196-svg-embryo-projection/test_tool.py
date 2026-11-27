import os
import sys
import unittest
import xml.etree.ElementTree as ET

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402

NS = "{http://www.w3.org/2000/svg}"


class TestSVG(unittest.TestCase):
    def test_valid_xml_and_counts(self):
        for s in range(4):
            xyz, lab = tool.toy_embryo(np.random.default_rng(s), n=600)
            for mp in (None, 250):
                root = ET.fromstring(tool.write_svg(xyz, lab, max_points=mp, seed=s))
                circles = root.findall(f"{NS}circle")
                self.assertEqual(len(circles), 600 if mp is None else 250)
                for c in circles:
                    self.assertTrue(0 <= float(c.get("cx")) <= 640)
                    self.assertTrue(0 <= float(c.get("cy")) <= 480)

    def test_colour_consistent_per_category(self):
        xyz, lab = tool.toy_embryo(np.random.default_rng(1), n=500)
        root = ET.fromstring(tool.write_svg(xyz, lab))
        seen = {}
        for c in root.findall(f"{NS}circle"):
            seen.setdefault(c.get("data-label"), set()).add(c.get("fill"))
        self.assertTrue(all(len(v) == 1 for v in seen.values()))
        self.assertEqual(len({next(iter(v)) for v in seen.values()}), len(seen))

    def test_aspect_ratio_and_up_is_up(self):
        xyz = np.array([[0, 0, 0], [200, 0, 0], [0, 100, 0]], float)
        px, py, _, scale = tool.layout(xyz, "xy")
        self.assertAlmostEqual((px[1] - px[0]) / (py[0] - py[2]), 2.0)
        self.assertLess(py[2], py[0])

    def test_painter_order_and_escaping(self):
        xyz = np.array([[0, 0, 5], [1, 1, -5], [2, 0, 0]], float)
        svg = tool.write_svg(xyz, ["a", "<b&c>", "a"])
        root = ET.fromstring(svg)
        labels = [c.get("data-label") for c in root.findall(f"{NS}circle")]
        self.assertEqual(labels[0], "<b&c>")  # deepest (z=-5) first
        self.assertEqual(tool.write_svg(xyz, ["a", "b", "a"]), tool.write_svg(xyz, ["a", "b", "a"]))

    def test_run_deterministic(self):
        self.assertEqual(tool.run(3), tool.run(3))


if __name__ == "__main__":
    unittest.main()
