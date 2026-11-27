import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402


class TestCreFlox(unittest.TestCase):
    def test_simulation_matches_closed_forms(self):
        for s in range(5):
            r = tool.run(s)
            e, m = r["expected_closed_form"], r["simulated"]
            self.assertLess(abs(m["fraction_homozygous_deleted"] - e["homozygous_deleted"]), 0.01)
            self.assertLess(abs(m["fraction_heterozygous"] - e["heterozygous"]), 0.01)
            self.assertLess(abs(m["mean_protein_whole_sample"] - e["mean_protein"]), 0.01)
            self.assertLess(abs(m["P_homozygous_given_reporter_positive"] -
                                e["P_homozygous_given_reporter"]), 0.02)

    def test_dilution_ordering(self):
        for s in range(5):
            d = tool.run(s)["simulated"]["downstream_log2FC_vs_wildtype"]
            self.assertLess(d["homozygous_deleted_only"], d["cre_lineage_only"])
            self.assertLess(d["cre_lineage_only"], d["whole_sample"])
            self.assertLess(d["whole_sample"], 0)

    def test_perdurance_weakens_effect(self):
        for s in range(5):
            r = tool.run(s)
            self.assertLess(r["simulated_without_perdurance"]["homozygous_deleted_only"],
                            r["simulated"]["downstream_log2FC_vs_wildtype"]["homozygous_deleted_only"])

    def test_no_recombination_outside_lineage(self):
        sim = tool.simulate(np.random.default_rng(0))
        self.assertTrue(np.all(sim["alleles_excised"][~sim["lineage"]] == 0))
        self.assertTrue(np.all(sim["protein"][~sim["lineage"]] == 1.0))

    def test_decay_limits(self):
        self.assertAlmostEqual(tool.mean_decay(1.0, 1e6), 1.0, places=5)
        self.assertLess(tool.mean_decay(1.0, 1e-4), 1e-3)


if __name__ == "__main__":
    unittest.main()
