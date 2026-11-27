import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestTrajectory(unittest.TestCase):
    def test_noise_free_recovery(self):
        t = np.linspace(0, 30, 20)
        for tau in tool.TAU_GRID[[3, 15, 30]]:
            y = 72.0 - 9.0 * np.exp(-t / tau)
            a, b, tt, sse = tool.fit(t, y)
            self.assertAlmostEqual(a, 72.0, places=6)
            self.assertAlmostEqual(b, 9.0, places=6)
            self.assertAlmostEqual(tt, tau)
            self.assertLess(sse, 1e-12)

    def test_planted_jump_flagged_first(self):
        for seed in (1, 2, 3, 7):
            out = tool.run(seed)
            leap = [r for r in out["teams"] if r["team"] == "Leap-sim"][0]
            self.assertIsNotNone(leap["first_flag"])
            self.assertEqual(leap["first_flag"]["index"], out["planted_jump"]["index"])

    def test_clean_teams_rarely_flagged(self):
        total = 0
        for seed in (2, 3, 4, 5, 6, 8):
            out = tool.run(seed)
            total += sum(r["n_flags"] for r in out["teams"] if r["team"] != "Leap-sim")
        self.assertLessEqual(total, 1)

    def test_plateau_reasonable(self):
        for seed in (9, 10):
            teams, _ = tool.make_teams(seed, noise=0.2)
            for name, (t, y) in teams.items():
                if name == "Leap-sim":
                    continue
                p = tool.fit(t, y)
                self.assertLess(abs(tool.predict(p, 30.0) - y[-3:].mean()), 1.5)


if __name__ == "__main__":
    unittest.main()
