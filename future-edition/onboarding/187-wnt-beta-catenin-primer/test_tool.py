import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestWnt(unittest.TestCase):
    def test_no_feedback_matches_closed_form(self):
        for s in range(5):
            r = tool.run(s)
            self.assertAlmostEqual(r["dose_response"][-1]["B_no_feedback"],
                                   r["closed_form_check_B_W5_no_feedback"], places=3)

    def test_monotone_in_wnt(self):
        for s in range(5):
            tab = tool.run(s)["dose_response"]
            for key in ("B_no_feedback", "T_no_feedback", "B_with_feedback", "T_with_feedback"):
                vals = [row[key] for row in tab]
                self.assertTrue(all(b > a for a, b in zip(vals, vals[1:])), key)

    def test_feedback_dampens(self):
        for s in range(5):
            fc = tool.run(s)["B_fold_change_W5_vs_W0"]
            self.assertLess(fc["with_feedback"], fc["no_feedback"])

    def test_knockout_silences_output(self):
        for s in range(5):
            ko = tool.run(s)["knockout_s0_at_W5"]
            self.assertLess(ko["B"], 1e-6)
            self.assertLess(ko["T"], 1e-4)

    def test_target_steady_state_identity(self):
        p = dict(tool.PARAMS)
        B, T = tool.steady_state(1.0, p)
        hill = B ** p["n"] / (p["Kb"] ** p["n"] + B ** p["n"])
        self.assertAlmostEqual(T, p["vmax"] * hill / p["kT"], places=4)


if __name__ == "__main__":
    unittest.main()
