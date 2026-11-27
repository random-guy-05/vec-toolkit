import importlib.util
import pathlib
import unittest

import numpy as np

_spec = importlib.util.spec_from_file_location("bd042_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestLattice(unittest.TestCase):
    def test_decodes_truth_size(self):
        for s in range(6):
            r = tool.run_demo(s)
            self.assertEqual(r["decoded_truth_set_size_from_board"], r["true_truth_set_size"])

    def test_ties(self):
        for s in range(4):
            r = tool.run_demo(s)
            t = r["tied_pair_fraction"]
            self.assertGreater(t["lattice_k_over_n"], t["effect_weighted"])
            self.assertEqual(t["effect_weighted"], 0.0)

    def test_one_flip_exact(self):
        for s in range(4):
            r = tool.run_demo(s)["one_flip_probe"]
            self.assertAlmostEqual(r["delta_adding_member"], r["one_over_n"], places=6)
            self.assertEqual(r["delta_adding_nonmember"], 0.0)

    def test_decode_closed_form(self):
        self.assertEqual(tool.decode_lattice_n([3 / 7, 5 / 7, 1 / 7], 6), 7)
        self.assertEqual(tool.decode_lattice_n(np.round([3 / 46, 17 / 46, 29 / 46, 31 / 46], 4), 4), 46)


if __name__ == "__main__":
    unittest.main()
