import importlib.util
import os
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_SPEC = importlib.util.spec_from_file_location("pm_137_tool", os.path.join(_HERE, "tool.py"))
tool = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(tool)


class TestLatentShift(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(0)
        self.ctrl, self.pert, self.tc = tool.make_data(rng, n_genes=20, n_cells=60)

    def test_full_rank_linear_latent_equals_gene_space_shift(self):
        ct, pt, new = np.vstack(self.ctrl[1:]), np.vstack(self.pert[1:]), self.ctrl[0]
        pca = tool.fit_pca(np.vstack(self.ctrl + self.pert[1:]), 20)
        np.testing.assert_allclose(tool.latent_shift_predict(new, ct, pt, pca),
                                   tool.gene_space_shift_predict(new, ct, pt), atol=1e-9)

    def test_latent_change_is_projected_gene_shift(self):
        ct, pt, new = np.vstack(self.ctrl[1:]), np.vstack(self.pert[1:]), self.ctrl[0]
        for k in (2, 5, 9):
            pca = tool.fit_pca(np.vstack(self.ctrl + self.pert[1:]), k)
            P = pca[1]
            change = tool.latent_shift_predict(new, ct, pt, pca) - tool.decode(tool.encode(new, pca), pca)
            shift = pt.mean(0) - ct.mean(0)
            np.testing.assert_allclose(change, np.tile(shift @ P.T @ P, (len(new), 1)), atol=1e-9)

    def test_response_orthogonal_to_latent_is_lost(self):
        rng = np.random.default_rng(1)
        X = rng.normal(size=(200, 10))
        X[:, 8:] = 0.0  # last two genes never vary
        pca = tool.fit_pca(X, 5)
        pert = X[:100].copy()
        pert[:, 9] += 3.0
        pred = tool.latent_shift_predict(X[100:], X[:100], pert, pca)
        np.testing.assert_allclose(pred[:, 9], 0.0, atol=1e-9)

    def test_error_grows_with_type_specificity_over_seeds(self):
        for seed in range(3):
            errs = []
            for g in (0.0, 0.5, 1.5):
                c, p, t = tool.make_data(np.random.default_rng(seed), gamma=g)
                errs.append(tool.leave_one_type_out(c, p, t)["latent_shift"])
            self.assertTrue(errs[0] < errs[1] < errs[2])
            self.assertLess(errs[0], 0.2)

    def test_control_only_latent_misses_new_directions_over_seeds(self):
        for seed in range(3):
            c, p, t = tool.make_data(np.random.default_rng(seed), outside=True)
            ctrl_only = tool.leave_one_type_out(c, p, t, latent_from="controls")
            with_pert = tool.leave_one_type_out(c, p, t, latent_from="all")
            self.assertGreater(ctrl_only["latent_shift"], 0.9)
            self.assertLess(with_pert["latent_shift"], 0.2)
            self.assertLess(ctrl_only["gene_space_shift"], 0.2)


if __name__ == "__main__":
    unittest.main()
