import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("geometry_%s_tool" % os.path.basename(_HERE).split("-")[0], os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


def _same(a, b):
    return np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]) and np.allclose(a[2], b[2], atol=1e-12)


class TestGridHash(unittest.TestCase):
    def test_matches_brute_force_open(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            X = rng.normal(0, 40, (1500, 3)) - 500.0        # negative coordinates
            r = rng.uniform(5, 25)
            self.assertTrue(_same(tool.radius_pairs(X, r), tool.brute_pairs(X, r)))

    def test_matches_brute_force_periodic(self):
        for seed in range(5):
            rng = np.random.default_rng(seed)
            L = np.array([100.0, 130.0, 90.0])
            X = rng.uniform(-50, 200, (1500, 3))            # wrapped into the box
            r = rng.uniform(5, 29)
            self.assertTrue(_same(tool.radius_pairs(X, r, box=L), tool.brute_pairs(X, r, box=L)))

    def test_boundary_inclusive_and_duplicates(self):
        # points on a lattice of spacing exactly r: neighbours at distance r are included
        g = np.arange(5) * 10.0
        X = np.array(np.meshgrid(g, g, g, indexing="ij")).reshape(3, -1).T
        X = np.vstack([X, X[:3]])                           # three duplicated cells
        a = tool.radius_pairs(X, 10.0)
        self.assertTrue(_same(a, tool.brute_pairs(X, 10.0)))
        self.assertEqual(int(np.sum(a[2] == 0)), 3)
        # 5x5x5 lattice alone: exactly the 3 * 4 * 25 axis-aligned edges at distance r
        b = tool.radius_pairs(X[:125], 10.0)
        self.assertEqual(len(b[0]), 300)
        self.assertTrue(np.all(b[2] == 10.0))

    def test_periodic_mean_degree_closed_form(self):
        z = []
        for seed in range(5):
            rng = np.random.default_rng(seed)
            n, L, r = 8000, 200.0, 15.0
            i, j, _ = tool.radius_pairs(rng.uniform(0, L, (n, 3)), r, box=L)
            deg = tool.degrees(n, i, j)
            mu = tool.expected_degree_periodic(n, r, L)
            # SE of the mean degree: Var(2E)/n^2 with E ~ Binomial(n(n-1)/2, p)
            p = mu / (n - 1)
            se = 2 * np.sqrt(n * (n - 1) / 2 * p * (1 - p)) / n
            z.append((deg.mean() - mu) / se)
            self.assertAlmostEqual(deg.var() / deg.mean(), 1 - p, delta=0.08)
        self.assertLess(np.max(np.abs(z)), 4.0)

    def test_halfspace_fraction_formula(self):
        r = 7.0
        self.assertAlmostEqual(float(tool.ball_fraction_inside_halfspace(0.0, r)), 0.5, places=12)
        self.assertAlmostEqual(float(tool.ball_fraction_inside_halfspace(r, r)), 1.0, places=12)
        d = np.linspace(0, r, 50)
        self.assertTrue(np.all(np.diff(tool.ball_fraction_inside_halfspace(d, r)) > 0))
        # Monte Carlo check of the cap formula
        rng = np.random.default_rng(0)
        u = rng.normal(size=(400000, 3))
        u *= (r * rng.random(400000) ** (1 / 3) / np.linalg.norm(u, axis=1))[:, None]
        for dist in (1.0, 3.5, 6.0):
            self.assertAlmostEqual(np.mean(u[:, 0] > -dist), float(tool.ball_fraction_inside_halfspace(dist, r)), delta=0.004)

    def test_face_cells_have_half_degree(self):
        rng = np.random.default_rng(2)
        n, L, r = 20000, 250.0, 15.0
        X = rng.uniform(0, L, (n, 3))
        i, j, _ = tool.radius_pairs(X, r)
        deg = tool.degrees(n, i, j)
        dface = np.sort(np.minimum(X, L - X), axis=1)
        m = (dface[:, 0] < 0.05 * r) & (dface[:, 1] > r)
        ratio = deg[m].mean() / tool.expected_degree_periodic(n, r, L)
        self.assertAlmostEqual(ratio, 0.51, delta=0.04)

    def test_work_is_far_below_brute_force(self):
        rng = np.random.default_rng(4)
        n = 20000
        *_, work = tool.radius_pairs(rng.uniform(0, 270, (n, 3)), 15.0, return_work=True)
        # 27 cubes of side r vs a ball of radius r: about 27 / 4.19 = 6.4x the true degree
        self.assertLess(work, 0.01 * n * (n - 1) / 2)

    def test_csr_symmetric(self):
        rng = np.random.default_rng(5)
        X = rng.uniform(0, 100, (600, 3))
        i, j, d = tool.radius_pairs(X, 12.0)
        indptr, ind, val = tool.to_csr(600, i, j, d)
        A = np.zeros((600, 600))
        for a in range(600):
            A[a, ind[indptr[a]:indptr[a + 1]]] = val[indptr[a]:indptr[a + 1]]
        self.assertTrue(np.allclose(A, A.T))
        self.assertTrue(np.array_equal(np.diff(indptr), tool.degrees(600, i, j)))

    def test_small_periodic_box_rejected(self):
        with self.assertRaises(ValueError):
            tool.radius_pairs(np.zeros((5, 3)), 10.0, box=25.0)

    def test_demo_runs(self):
        out = tool.run_demo(1)
        self.assertTrue(out["exactness_vs_brute_force"]["identical_edge_sets"])


if __name__ == "__main__":
    unittest.main()
