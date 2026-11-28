import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestMondrian(unittest.TestCase):
    def test_every_class_covered(self):
        alpha = 0.1
        reps = [tool.one_run(s, alpha) for s in range(25)]
        cov = np.mean([r["mondrian"][0] for r in reps], 0)
        self.assertTrue(np.all(cov >= 1 - alpha - 0.012), cov)
        self.assertTrue(np.all(cov <= 1 - alpha + 0.04), cov)

    def test_marginal_undercovers_the_hard_rare_class(self):
        alpha = 0.1
        reps = [tool.one_run(s, alpha) for s in range(25)]
        cov = np.mean([r["marginal"][0] for r in reps], 0)
        overall = np.mean([r["marginal"][1] for r in reps])
        self.assertGreaterEqual(overall, 1 - alpha - 0.01)      # the average looks fine ...
        self.assertLess(cov[3], 1 - alpha - 0.15)               # ... the rare type is not
        self.assertGreater(cov[0], 1 - alpha + 0.02)            # a common type is over-covered

    def test_mondrian_pays_with_larger_sets_for_rare_type(self):
        r = tool.one_run(3, 0.1)
        self.assertGreater(r["mondrian"][2], r["marginal"][2])

    def test_too_few_cells_gives_infinite_threshold(self):
        P = np.full((5, 3), 1 / 3)
        th = tool.mondrian_thresholds(P, np.array([0, 0, 0, 1, 2]), 0.1)
        self.assertTrue(np.isinf(th[1]) and np.isinf(th[2]))
        self.assertTrue(np.all(tool.prediction_sets(P, th)[:, 1]))

    def test_minimum_class_size_boundary(self):
        # finite threshold needs ceil((n + 1)(1 - alpha)) <= n, i.e. n >= 9 when alpha = 0.1
        for n, finite in ((8, False), (9, True), (19, True)):
            P = np.tile([[0.7, 0.3]], (n, 1))
            th = tool.mondrian_thresholds(P, np.zeros(n, int), 0.1)
            self.assertEqual(bool(np.isfinite(th[0])), finite, n)

    def test_threshold_uses_only_own_class(self):
        P = np.array([[0.9, 0.1], [0.8, 0.2], [0.3, 0.7], [0.4, 0.6]] * 10)
        y = np.array([0, 0, 1, 1] * 10)
        th = tool.mondrian_thresholds(P, y, 0.2)
        self.assertAlmostEqual(th[0], 0.2, places=9)       # scores 0.1 / 0.2 in class 0
        self.assertAlmostEqual(th[1], 0.4, places=9)       # scores 0.3 / 0.4 in class 1


if __name__ == "__main__":
    unittest.main()
