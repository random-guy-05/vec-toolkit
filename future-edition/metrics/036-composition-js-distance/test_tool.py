import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestJS(unittest.TestCase):
    def test_js_properties(self):
        for seed in range(4):
            rng = np.random.default_rng(seed)
            p, q = rng.dirichlet(np.ones(6)), rng.dirichlet(np.ones(6))
            self.assertAlmostEqual(tool.js_bits(p, q), tool.js_bits(q, p), places=12)
            self.assertAlmostEqual(tool.js_bits(p, p), 0.0, places=12)
            self.assertTrue(0 <= tool.js_bits(p, q) <= 1)
        self.assertAlmostEqual(tool.js_bits(np.array([1.0, 0]), np.array([0, 1.0])), 1.0)

    def test_finite_sample_floor(self):
        for seed in range(3):
            rng = np.random.default_rng(seed)
            k, n = 10, 2000
            p = rng.dirichlet(np.ones(k) * 5)
            sims = [tool.js_bits(rng.multinomial(n, p) / n, rng.multinomial(n, p) / n) for _ in range(300)]
            self.assertAlmostEqual(np.mean(sims) / tool.js_floor_bits(k, n), 1.0, delta=0.15)

    def test_floor_grows_with_K(self):
        for seed in range(3):
            rows = tool.run(seed)["by_K"]
            self.assertLess(rows[0]["floor_approx"], rows[-1]["floor_approx"])
            self.assertLess(np.mean([r["js_replicate"] for r in rows[:2]]), np.mean([r["js_replicate"] for r in rows[-2:]]))
            k8 = [r for r in rows if r["K"] == 8][0]
            self.assertGreater(k8["js_shifted_8pct"], k8["js_replicate"])


if __name__ == "__main__":
    unittest.main()
