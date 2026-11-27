import importlib.util
import pathlib
import unittest

_spec = importlib.util.spec_from_file_location("bd049_tool", pathlib.Path(__file__).with_name("tool.py"))
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)


class TestProbes(unittest.TestCase):
    def setUp(self):
        self.runs = [tool.run_demo(s) for s in range(4)]

    def test_precision_only_is_hackable(self):
        for r in self.runs:
            p = r["knn_precision_only"]["probes"]
            self.assertEqual(p["collapse_to_centroids_50pct"]["verdict"], "VIOLATION")
            self.assertEqual(p["duplicate_best_10pct"]["verdict"], "VIOLATION")

    def test_energy_never_violates(self):
        for r in self.runs:
            verdicts = [v["verdict"] for v in r["negative_energy_distance"]["probes"].values()]
            self.assertNotIn("VIOLATION", verdicts)
            self.assertGreaterEqual(verdicts.count("penalised"), 3)
            for v in r["negative_energy_distance"]["probes"].values():
                if v["verdict"] != "INSENSITIVE":
                    self.assertLess(v["delta"], 0)

    def test_mean_profile_blind_to_collapse(self):
        for r in self.runs:
            self.assertEqual(r["mean_profile_correlation"]["probes"]["collapse_to_centroids_50pct"]["verdict"],
                             "INSENSITIVE")


if __name__ == "__main__":
    unittest.main()
