import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestMultitask(unittest.TestCase):
    def test_small_lambda_gives_separate_ols(self):
        rng = np.random.default_rng(0)
        Xs, ys, _, _ = tool.make_tasks(rng, [40, 50, 60], 4, 0.5)
        _, W = tool.fit_multitask(Xs, ys, 1e-7)
        for k in range(3):
            ols = np.linalg.lstsq(tool._aug(Xs[k]), ys[k], rcond=None)[0]
            self.assertTrue(np.allclose(W[k], ols, atol=1e-4))

    def test_large_lambda_gives_pooled_ols(self):
        rng = np.random.default_rng(1)
        Xs, ys, _, _ = tool.make_tasks(rng, [40, 50, 60], 4, 0.5)
        _, W = tool.fit_multitask(Xs, ys, 1e9)
        wp = tool.pooled_ols(Xs, ys)
        for k in range(3):
            self.assertTrue(np.allclose(W[k], wp, atol=1e-4))

    def test_loo_matches_brute_force(self):
        rng = np.random.default_rng(2)
        Xs, ys, _, _ = tool.make_tasks(rng, [9, 11, 14], 3, 0.5)
        lam = 2.0
        fast = tool.loo_mse(Xs, ys, lam)
        errs = []
        for k in range(3):
            for i in range(len(Xs[k])):
                X2 = [x.copy() for x in Xs]
                y2 = [y.copy() for y in ys]
                X2[k] = np.delete(Xs[k], i, 0)
                y2[k] = np.delete(ys[k], i)
                _, W = tool.fit_multitask(X2, y2, lam)
                errs.append((ys[k][i] - tool._aug(Xs[k][i:i + 1]) @ W[k])[0] ** 2)
        self.assertAlmostEqual(fast, float(np.mean(errs)), places=6)

    def test_shrinkage_helps_rare_types_when_tasks_are_similar(self):
        rs = [tool.evaluate(s, 0.3) for s in range(20)]
        sh = np.mean([r["shrunk"][:4].mean() for r in rs])
        self.assertLess(sh, 0.75 * np.mean([r["separate"][:4].mean() for r in rs]))
        self.assertLess(sh, 0.7 * np.mean([r["pooled"][:4].mean() for r in rs]))

    def test_identical_tasks_choose_large_lambda(self):
        lam = [tool.evaluate(s, 0.0)["lam"] for s in range(20)]
        self.assertGreater(np.median(lam), 1e3)
        rs = [tool.evaluate(s, 0.0) for s in range(20)]
        self.assertLess(np.mean([r["shrunk"].mean() for r in rs]), 1.2 * np.mean([r["pooled"].mean() for r in rs]))

    def test_very_different_tasks_choose_small_lambda(self):
        lam = [tool.evaluate(s, 1.5)["lam"] for s in range(20)]
        self.assertLess(np.median(lam), 3.0)
        rs = [tool.evaluate(s, 1.5) for s in range(20)]
        self.assertLess(np.mean([r["shrunk"][4:].mean() for r in rs]), 1.2 * np.mean([r["separate"][4:].mean() for r in rs]))
        self.assertLess(np.mean([r["shrunk"].mean() for r in rs]), 0.2 * np.mean([r["pooled"].mean() for r in rs]))


if __name__ == "__main__":
    unittest.main()
