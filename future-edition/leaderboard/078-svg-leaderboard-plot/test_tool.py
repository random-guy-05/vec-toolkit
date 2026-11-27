import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402

NS = "{http://www.w3.org/2000/svg}"


class TestSvg(unittest.TestCase):
    def test_linear_map(self):
        self.assertEqual(tool.lin(5, 0, 10, 100, 200), 150)
        self.assertEqual(tool.lin(0, 0, 10, 100, 200), 100)

    def test_dots_sorted_and_placed(self):
        for seed in (1, 2, 3):
            names, vals, s, lo, hi = tool.make_board(seed)
            root = ET.fromstring(tool.dot_interval_svg(names, s, lo, hi))
            circles = root.findall(".//%scircle" % NS)
            self.assertEqual(len(circles), len(names))
            cy = [float(c.get("cy")) for c in circles]
            cx = [float(c.get("cx")) for c in circles]
            self.assertTrue(all(b > a for a, b in zip(cy, cy[1:])))   # top to bottom
            self.assertTrue(all(b <= a for a, b in zip(cx, cx[1:])))  # scores descending
            lines = root.findall(".//%sg/%sline" % (NS, NS))
            for c, ln in zip(circles, lines):
                self.assertLessEqual(float(ln.get("x1")), float(c.get("cx")))
                self.assertGreaterEqual(float(ln.get("x2")), float(c.get("cx")))

    def test_escaping(self):
        names, vals, s, lo, hi = tool.make_board(4)
        svg = tool.metric_heatmap_svg(names, tool.METRICS, vals)
        root = ET.fromstring(svg)
        texts = [t.text for t in root.iter("%stext" % NS)]
        self.assertIn("Dahlia & <Co>", texts)

    def test_heatmap_cells_and_colours(self):
        names, vals, s, lo, hi = tool.make_board(5)
        root = ET.fromstring(tool.metric_heatmap_svg(names, tool.METRICS, vals))
        cells = [r for r in root.iter("%srect" % NS) if (r.get("class") or "").startswith("cell")]
        self.assertEqual(len(cells), len(names) * len(tool.METRICS))
        self.assertTrue(all(c.get("fill") in tool.RAMP for c in cells))
        for c in cells:  # class step matches the fallback fill
            self.assertEqual(tool.RAMP[int(c.get("class").split()[1][1:])], c.get("fill"))

    def test_percentile_ranks(self):
        np.testing.assert_allclose(tool.percentile_ranks([1, 2, 3]), [0, 0.5, 1])
        np.testing.assert_allclose(tool.percentile_ranks([1, 1, 3]), [0.25, 0.25, 1])

    def test_deterministic_and_writes(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = tool.run(6, d), tool.run(6)
            self.assertEqual(a["svg"]["dot_interval"]["sha256_12"], b["svg"]["dot_interval"]["sha256_12"])
            self.assertTrue(os.path.exists(a["svg"]["metric_heatmap"]["written_to"]))


if __name__ == "__main__":
    unittest.main()
