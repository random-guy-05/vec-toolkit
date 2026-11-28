import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestFineTune(unittest.TestCase):
    def test_limits(self):
        rng = np.random.default_rng(0)
        X = rng.normal(size=(60, 4))
        y = X @ rng.normal(size=4) + 1 + rng.normal(0, .3, 60)
        w_src = np.array([2.0, 1, -1, 0.5, 0.0])
        self.assertTrue(np.allclose(tool.fine_tune(X, y, w_src, 1e12)[1:], w_src[1:], atol=1e-6))
        A = tool._augment(X)
        ols = np.linalg.lstsq(A, y, rcond=None)[0]
        self.assertTrue(np.allclose(tool.fine_tune(X, y, w_src, 1e-9), ols, atol=1e-5))

    def test_loo_matches_brute_force(self):
        rng = np.random.default_rng(1)
        X = rng.normal(size=(25, 5))
        y = rng.normal(size=25)
        w_src = rng.normal(size=6)
        for lam in (0.1, 3.0):
            fast = tool.loo_residuals(X, y, w_src, lam)
            slow = []
            for i in range(25):
                m = np.arange(25) != i
                w = tool.fine_tune(X[m], y[m], w_src, lam)
                slow.append(y[i] - tool.predict(X[i:i + 1], w)[0])
            self.assertTrue(np.allclose(fast, slow, atol=1e-6))

    def test_beats_both_baselines_for_moderate_shift(self):
        rs = [tool.evaluate(s, 20, 0.3, 15) for s in range(40)]
        m = {k: np.mean([r[k] for r in rs]) for k in rs[0]}
        self.assertLess(m["fine_tuned"], 0.6 * m["target_only"])
        self.assertLess(m["fine_tuned"], 0.85 * m["source_only"])

    def test_lambda_tracks_shift_size(self):
        lam = {}
        for sd in (0.0, 1.5):
            lam[sd] = np.median([tool.evaluate(s, 20, sd, 40)["lam"] for s in range(30)])
        self.assertGreater(lam[0.0], 20 * lam[1.5])

    def test_large_shift_not_worse_than_target_only(self):
        rs = [tool.evaluate(s, 20, 1.5, 60) for s in range(30)]
        self.assertLess(np.mean([r["fine_tuned"] for r in rs]), 1.1 * np.mean([r["target_only"] for r in rs]))

    def test_no_shift_stays_near_source(self):
        for n_t, bound in ((10, 1.6), (40, 1.15)):
            rs = [tool.evaluate(s, 20, 0.0, n_t) for s in range(30)]
            ft, src = np.mean([r["fine_tuned"] for r in rs]), np.mean([r["source_only"] for r in rs])
            self.assertLess(ft, bound * src)
            self.assertLess(ft, 0.1 * np.mean([r["target_only"] for r in rs]) if n_t == 10 else 0.6 * np.mean([r["target_only"] for r in rs]))


if __name__ == "__main__":
    unittest.main()
