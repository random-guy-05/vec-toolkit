import importlib.util
import pathlib
import sys
import unittest

import numpy as np

_p = pathlib.Path(__file__).with_name("tool.py")
_s = importlib.util.spec_from_file_location("tool_171", _p)
tool = importlib.util.module_from_spec(_s)
sys.modules["tool_171"] = tool
_s.loader.exec_module(tool)


def random_dag(rng, n_steps=12):
    """Random layered DAG; artefact ids are strings standing in for hashes."""
    steps, arts = [], [f"raw{i}" for i in range(3)]
    for k in range(n_steps):
        ins = list(rng.choice(arts, size=min(len(arts), int(rng.integers(1, 3))), replace=False))
        out = f"a{k}"
        steps.append({"name": f"s{k}", "inputs": ins, "outputs": [out]})
        arts.append(out)
    return steps


class TestLineage(unittest.TestCase):
    def test_demo_across_seeds(self):
        for seed in (0, 7, 8):
            r = tool.demo(seed)
            self.assertEqual(r["leaky_pipeline"]["forbidden_in_lineage"], ["heldout_probe"])
            self.assertEqual(len(r["leaky_pipeline"]["forbidden_paths"]["heldout_probe"]), 3)
            self.assertNotIn("qc", r["leaky_pipeline"]["lineage_steps"])
            self.assertEqual(r["clean_pipeline"]["forbidden_in_lineage"], [])
            self.assertIn("qc", r["rebuild_if_external_ref_changes"])
            self.assertNotIn("qc", r["with_feedback_loop"]["steps_on_cycles"])
            self.assertIn("qc", r["with_feedback_loop"]["unorderable_steps"])
            self.assertEqual(r["heldout_not_declared_raw"]["orphan_inputs"], ["heldout_probe"])

    def test_topological_order_respects_edges_on_random_dags(self):
        for seed in range(10):
            steps = random_dag(np.random.default_rng(seed))
            g = tool.build_graph(steps)
            order, cyc = tool.topo_order(g)
            self.assertEqual(cyc, [])
            pos = {n: i for i, n in enumerate(order)}
            for c, ps in g["parents"].items():
                for p in ps:
                    self.assertLess(pos[p], pos[c])

    def test_lineage_and_impact_are_dual(self):
        # b is in lineage(a) iff a is impacted by b (for produced artefacts)
        for seed in range(5):
            steps = random_dag(np.random.default_rng(seed))
            g = tool.build_graph(steps)
            arts = [s["outputs"][0] for s in steps]
            for a in arts:
                lin = tool.lineage(g, a)["artefacts"] - {a}
                for b in arts + ["raw0", "raw1", "raw2"]:
                    if b == a:
                        continue
                    self.assertEqual(b in lin, a in tool.impacted(g, b)["artefacts"], (seed, a, b))


if __name__ == "__main__":
    unittest.main()
