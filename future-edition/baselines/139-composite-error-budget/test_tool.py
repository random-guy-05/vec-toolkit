import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import tool  # noqa: E402

SEEDS = (1, 2, 3, 7)


class TestCompositeErrorBudget(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = {s: tool.run(s) for s in SEEDS}

    def test_identity_exact(self):
        rng = np.random.default_rng(0)
        for _ in range(20):
            e1, e2 = rng.normal(size=(2, 4, 7))
            p = rng.dirichlet(np.ones(4))
            d = tool.decompose(e1, e2, p)
            self.assertAlmostEqual(d["total"], d["control"] + d["effect"] + d["cross"], places=12)
        for r in self.runs.values():
            for row in r["by_horizon"].values():
                for v in row.values():
                    self.assertLess(v["identity_gap"], 1e-12)

    def test_cross_term_sign_constructed(self):
        e1 = np.ones((2, 3))
        p = np.array([0.5, 0.5])
        d = tool.decompose(e1, -0.5 * e1, p)   # opposing errors cancel
        self.assertLess(d["cross"], 0)
        self.assertAlmostEqual(d["total"], 0.25)
        d = tool.decompose(e1, 0.5 * e1, p)    # aligned errors compound
        self.assertGreater(d["cross"], 0)
        self.assertAlmostEqual(d["total"], 2.25)

    def test_copy_last_control_error_grows(self):
        for r in self.runs.values():
            c = [r["by_horizon"][f"h={h}"]["copy_last"]["control"] for h in (1, 2, 3, 4)]
            self.assertTrue(all(a < b for a, b in zip(c, c[1:])), c)
            # linear drift: copy-last control error is quadratic in h
            self.assertTrue(10 < c[3] / c[0] < 22, c)
            self.assertEqual(r["by_horizon"]["h=4"]["copy_last"]["dominant"], "control")

    def test_trend_beats_copy_last_control(self):
        for r in self.runs.values():
            h4 = r["by_horizon"]["h=4"]
            self.assertLess(h4["linear_trend"]["control"], h4["copy_last"]["control"])

    def test_shared_control_makes_errors_cancel(self):
        for r in self.runs.values():
            sc = r["shared_control_cross_term"]
            self.assertGreater(sc["trend_weight_of_ko_stage"], 0)
            self.assertLess(sc["closed_form_difference"], 0)
            self.assertLess(sc["measured_difference"], 0)
            tol = 3 * sc["difference_standard_error"] + 0.2 * abs(sc["closed_form_difference"])
            self.assertAlmostEqual(sc["measured_difference"], sc["closed_form_difference"], delta=tol)

    def test_deterministic(self):
        self.assertEqual(tool.run(5), tool.run(5))


if __name__ == "__main__":
    unittest.main()
