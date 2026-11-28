import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("preprocessing_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)

class TestAmbient(unittest.TestCase):
    def test_contamination_fraction_recovered(self):
        for seed in range(1, 5):
            for rho in (0.05, 0.1, 0.2):
                counts, empty, typ, markers, soup, prof = tool.simulate(seed, rho=rho)
                X = counts[~empty]
                p = tool.ambient_profile(counts, empty, pseudo=0.5)
                groups = {t: np.nonzero(typ == t)[0] for t in markers}
                rho_hat, per = tool.estimate_rho_by_group(X, p, markers, groups)
                self.assertAlmostEqual(rho_hat, rho, delta=0.06 * rho)
                for v in per.values():
                    self.assertAlmostEqual(v, rho, delta=0.15 * rho)

    def test_exact_on_noise_free_expectations(self):
        rng = np.random.default_rng(0)
        p = rng.dirichlet(np.ones(50))
        n = rng.uniform(1000, 5000, 80)
        X = np.hstack([0.07 * n[:, None] * p[None, :], 0.93 * n[:, None]])   # last column: the cell's own RNA
        p = np.r_[p, 0.0]
        got = tool.estimate_contamination(X, p, np.arange(10, 30), np.arange(80))
        self.assertAlmostEqual(got, 0.07, places=12)

    def test_ambient_profile_is_close_to_the_true_soup(self):
        for seed in range(1, 4):
            counts, empty, typ, markers, soup, prof = tool.simulate(seed, rho=0.1)
            p = tool.ambient_profile(counts, empty)
            self.assertAlmostEqual(p.sum(), 1.0, places=12)
            self.assertLess(np.abs(p - soup).sum(), 0.08)

    def test_subtraction_removes_leakage_and_keeps_own_markers(self):
        for seed in range(1, 4):
            for rho in (0.1, 0.2):
                counts, empty, typ, markers, soup, prof = tool.simulate(seed, rho=rho)
                X = counts[~empty]
                p = tool.ambient_profile(counts, empty, pseudo=0.5)
                Xc = tool.subtract_ambient(X, p, rho, typ, seed=seed)
                leak = lambda Z: sum(Z[np.ix_(typ == t, np.concatenate([markers[h] for h in markers if h != t]))].sum() for t in markers)
                self.assertLess(leak(Xc), 0.03 * leak(X))
                kept = sum(Xc[np.ix_(typ == t, markers[t])].sum() for t in markers) / sum(X[np.ix_(typ == t, markers[t])].sum() for t in markers)
                want = (1 - rho) / (1 - rho + rho / 3)       # three equal types: soup holds 1/3 of each marker's own share
                self.assertAlmostEqual(kept, want, delta=0.02)
                self.assertTrue(np.all(Xc <= X) and np.all(Xc >= 0))

    def test_no_contamination_means_no_change(self):
        counts, empty, typ, markers, soup, prof = tool.simulate(2, rho=0.0)
        X = counts[~empty]
        p = tool.ambient_profile(counts, empty, pseudo=0.5)
        groups = {t: np.nonzero(typ == t)[0] for t in markers}
        rho_hat, _ = tool.estimate_rho_by_group(X, p, markers, groups)
        self.assertEqual(rho_hat, 0.0)
        self.assertTrue(np.array_equal(tool.subtract_ambient(X, p, 0.0, typ), X))

    def test_wrong_marker_genes_bias_rho_upwards(self):
        counts, empty, typ, markers, soup, prof = tool.simulate(3, rho=0.1)
        X = counts[~empty]
        p = tool.ambient_profile(counts, empty, pseudo=0.5)
        own = markers[0]                                  # cells of type 0 DO express these
        bad = tool.estimate_contamination(X, p, own, np.nonzero(typ == 0)[0])
        self.assertGreater(bad, 3 * 0.1)


if __name__ == "__main__":
    unittest.main()
