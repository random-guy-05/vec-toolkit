import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("tool_155", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestForkingPaths(unittest.TestCase):
    def test_wy_adjusted_ge_raw_and_single_path_equivalence(self):
        rng = np.random.default_rng(0)
        obs = rng.normal(size=5)
        perm = rng.normal(size=(999, 5))
        raw = tool.per_path_p(obs, perm)
        adj = tool.westfall_young_maxt(obs, perm)
        self.assertTrue(np.all(adj >= raw - 1e-12))
        one = tool.westfall_young_maxt(obs[:1], perm[:, :1])
        self.assertAlmostEqual(one[0], tool.per_path_p(obs[:1], perm[:, :1])[0])

    def test_inflation_and_control(self):
        for seed in (1, 2):
            rng = np.random.default_rng(seed)
            s = tool.study(rng, sims=250, n_perm=99)
            self.assertEqual(s["n_paths"], 18)
            self.assertLess(s["single_prespecified_path"], 0.11)
            self.assertGreater(s["best_of_18_paths"], 1.8 * s["single_prespecified_path"])
            self.assertGreater(s["best_of_18_paths"], 0.1)
            self.assertLess(s["westfall_young_adjusted_best"], 0.1)

    def test_perm_labels_preserve_group_size(self):
        rng = np.random.default_rng(3)
        lab = np.arange(50) < 20
        P = tool.random_label_perms(rng, lab, 30)
        self.assertTrue(np.all(P.sum(1) == 20))


if __name__ == "__main__":
    unittest.main()
