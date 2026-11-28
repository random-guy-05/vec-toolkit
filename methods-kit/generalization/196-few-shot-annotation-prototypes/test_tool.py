import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("gen_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

SHOTS = (1, 5, 20)


class TestPrototypes(unittest.TestCase):
    def test_prototypes_are_class_means(self):
        rng = np.random.default_rng(0)
        Z, y = rng.normal(size=(30, 4)), np.repeat([2, 5, 7], 10)
        P = tool.prototypes(Z, y, [7, 2])
        self.assertTrue(np.allclose(P[0], Z[20:].mean(0)))
        self.assertTrue(np.allclose(P[1], Z[:10].mean(0)))

    def test_probabilities_follow_nearest_prototype(self):
        rng = np.random.default_rng(1)
        Z, P = rng.normal(size=(200, 3)), rng.normal(size=(4, 3))
        pr = tool.proto_proba(Z, P)
        self.assertTrue(np.allclose(pr.sum(1), 1.0))
        nearest = np.array([np.argmin(((P - z) ** 2).sum(1)) for z in Z])
        self.assertTrue(np.array_equal(pr.argmax(1), nearest))
        self.assertTrue(np.allclose(tool.proto_proba(Z, P, 1e-6).max(1), 1.0))      # cold softmax = hard label

    def test_whitening_makes_base_within_type_covariance_identity(self):
        rng = np.random.default_rng(2)
        X, y, base, _ = tool.make_atlas(rng)
        isb = np.isin(y, base)
        Z = tool.embed(X[isb], tool.fit_metric(X[isb], y[isb], shrink=0.0))
        yb = y[isb]
        R = np.vstack([Z[yb == c] - Z[yb == c].mean(0) for c in base])
        S = R.T @ R / (len(R) - len(base))
        self.assertTrue(np.allclose(S, np.eye(S.shape[0]), atol=1e-8))

    def test_accuracy_rises_with_shots(self):
        acc = np.mean([np.r_[r["euclidean"], r["base_type_whitening"]] for r in (tool.compare(s, SHOTS, 20) for s in range(3))], 0)
        for a in (acc[:3], acc[3:]):
            self.assertTrue(np.all(np.diff(a) > 0.03), a)
            self.assertGreater(a[0], 0.2)                       # above 5-way chance even with one cell

    def test_base_type_metric_transfers_to_novel_types(self):
        for s in range(4):
            r = tool.compare(s, SHOTS, 20)
            self.assertTrue(np.all(r["base_type_whitening"] > r["euclidean"] + 0.15), r)

    def test_no_gain_without_shared_nuisance(self):
        for s in range(3):
            r = tool.compare(s, SHOTS, 20, nuisance_sd=0.0)
            self.assertTrue(np.all(np.abs(r["base_type_whitening"] - r["euclidean"]) < 0.03), r)


if __name__ == "__main__":
    unittest.main()
