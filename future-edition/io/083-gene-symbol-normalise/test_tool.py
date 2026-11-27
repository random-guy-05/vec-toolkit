import importlib.util
import pathlib
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("io_083_tool", _p)
T = importlib.util.module_from_spec(_s); _s.loader.exec_module(T)
SEEDS = (0, 1, 2, 7, 21)


class TestNormalise(unittest.TestCase):
    def test_never_maps_to_wrong_gene(self):
        for s in SEEDS:
            r = T.run(s)
            self.assertEqual(r["wrong"], 0)
            # only the two "1-Mar" sources (March1, Marc1) stay unresolved
            self.assertEqual(r["unresolved"], 2)
            self.assertEqual(len(r["ambiguous"]), 2)
            self.assertEqual(r["ambiguous"][0]["candidates"], ["Marc1", "March1"])

    def test_each_rule(self):
        panel = ["Gata4", "Septin7", "ENSMUSG00000000001", "Nkx2-5"]
        names = ["Gata4", "7-Sep", "ENSMUSG00000000001.4", "NKX2-5"]
        m, rep = T.normalise_names(names, panel)
        self.assertEqual(m, panel)
        self.assertEqual([r["rule"] for r in rep["per_name"]], ["exact", "excel_date", "ensembl_version", "case"])
        m, _ = T.normalise_names(["Csx"], panel, aliases={"Csx": "Nkx2-5"})
        self.assertEqual(m, ["Nkx2-5"])
        m, _ = T.normalise_names(["Sep-07"], panel)
        self.assertEqual(m, ["Septin7"])

    def test_collision_exact_wins(self):
        m, rep = T.normalise_names(["Gata4", "GATA4"], ["Gata4"])
        self.assertEqual(m, ["Gata4", None])
        self.assertEqual(rep["per_name"][1]["rule"], "collision")
        m, rep = T.normalise_names(["GATA4", "gata4"], ["Gata4"])
        self.assertEqual(m, [None, None])

    def test_case_ambiguity_in_panel(self):
        m, rep = T.normalise_names(["ABC1"], ["Abc1", "ABC1x", "abc1"])
        self.assertIsNone(m[0]); self.assertEqual(rep["per_name"][0]["rule"], "ambiguous")

    def test_random_permutation_invariance(self):
        for s in SEEDS:
            rng = np.random.default_rng(s)
            panel = T.synthetic_panel(rng)
            names, truth, al = T.corrupt(rng, panel)
            perm = rng.permutation(len(names))
            m1, _ = T.normalise_names(names, panel, al)
            m2, _ = T.normalise_names([names[i] for i in perm], panel, al)
            self.assertEqual([m1[i] for i in perm], m2)


if __name__ == "__main__":
    unittest.main()
