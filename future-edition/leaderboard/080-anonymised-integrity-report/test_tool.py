import json
import math
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tool  # noqa: E402

SEEDS = (1, 2, 3, 7)


class TestEvidenceCombination(unittest.TestCase):
    def test_fisher_closed_form_properties(self):
        self.assertAlmostEqual(tool.fisher_bits([13.0]), 13.0, places=12)
        for gb in ([5.0, 5.0], [20.0, 1.0, 3.0], [40.0, 9.0, 0.5]):
            self.assertLess(tool.fisher_bits(gb), sum(gb))
            self.assertGreater(tool.fisher_bits(gb[:1] + [g + 2 for g in gb[1:]]), tool.fisher_bits(gb))
        # k = 2: p = 2^-S (1 + S ln 2)
        S = 12.0
        self.assertAlmostEqual(tool.fisher_bits([7.0, 5.0]), S - math.log2(1 + S * math.log(2)), places=12)

    def test_fisher_is_calibrated_under_the_null(self):
        rng = np.random.default_rng(0)
        for k in (2, 3, 4):
            P = rng.uniform(size=(20000, k))
            comb = np.array([2.0 ** -tool.fisher_bits([-math.log2(p) for p in row]) for row in P])
            for a in (0.01, 0.05, 0.2):
                self.assertLess(abs(np.mean(comb <= a) - a), 0.01 + 0.1 * a)

    def test_group_bonferroni_valid_under_full_dependence(self):
        rng = np.random.default_rng(1)
        p = rng.uniform(size=20000)
        g = np.array([tool.group_p([x, x]) for x in p])       # two copies of the same evidence
        for a in (0.01, 0.05):
            self.assertLessEqual(np.mean(g <= a), a + 0.003)

    def test_combined_never_exceeds_naive_sum(self):
        for s in SEEDS:
            _, ev, _ = tool.make_input(s)
            for ps in list(ev.values())[:200]:
                comb, naive, _ = tool.combine(ps)
                self.assertLessEqual(comb, naive + 1e-9)

    def test_grade_monotone(self):
        order = [None, "weak", "moderate", "strong"]
        vals = [order.index(tool.grade(e)) for e in (5.0, 1.0, 0.2, 0.05, 0.01, 1e-3, 1e-9)]
        self.assertEqual(vals, sorted(vals))


class TestReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = {s: tool.run(s) for s in SEEDS}

    def test_pseudonyms(self):
        ids = ["acct-%02d" % i for i in range(300)]
        a = tool.pseudonymise(ids, "s1")
        self.assertEqual(a, tool.pseudonymise(ids, "s1"))
        self.assertEqual(len(set(a.values())), len(ids))
        b = tool.pseudonymise(ids, "s2")
        self.assertTrue(all(a[i] != b[i] for i in ids))
        self.assertTrue(all("acct" not in v for v in a.values()))

    def test_no_raw_identifiers_and_lint_passes(self):
        for s in SEEDS:
            r = self.runs[s]
            self.assertEqual(r["self_check"]["raw_identifiers_in_output"], 0)
            self.assertNotIn("acct-", json.dumps(r))
            self.assertTrue(r["lint"]["passed"])
            for f in r["findings"]:
                self.assertIn("not proof", f["statement"])

    def test_lint_catches_problems(self):
        bad = ["acct-03 clearly cheated with acct-07.", "This proves collusion."]
        issues = tool.lint(bad, raw_ids=["acct-03", "acct-07"])
        joined = " ".join(issues)
        for needle in ("cheat", "proves", "collu", "raw identifier 'acct-03'", "no 'not proof' caveat"):
            self.assertIn(needle, joined)

    def test_planted_strong_pair_leads(self):
        for s in SEEDS:
            r = self.runs[s]
            self.assertEqual(r["findings"][0]["grade"], "strong")
            self.assertGreater(r["findings"][0]["naive_bit_sum"], r["findings"][0]["combined_bits"] + 20)
            self.assertGreaterEqual(r["self_check"]["planted_pairs_listed"], 2)
            self.assertEqual(sum(r["counts_by_grade"].values()), len(r["findings"]))
            self.assertEqual(r["pairs_below_reporting_threshold"] + len(r["findings"]), r["n_pairs_searched"])

    def test_null_boards_rarely_list_anything(self):
        listed, strong = [], 0
        for s in range(30):
            ids, ev, _ = tool.make_input(100 + s, plant=False)
            rep, _ = tool.build_report(ids, ev, "x")
            listed.append(len(rep["findings"]))
            strong += rep["counts_by_grade"]["strong"]
        self.assertLessEqual(np.mean(listed), 1.5)
        self.assertEqual(strong, 0)

    def test_salt_changes_names_not_evidence(self):
        a, b = tool.run(7, salt="one"), tool.run(7, salt="two")
        self.assertEqual([f["combined_bits"] for f in a["findings"]], [f["combined_bits"] for f in b["findings"]])
        self.assertNotEqual([f["entities"] for f in a["findings"]], [f["entities"] for f in b["findings"]])

    def test_deterministic(self):
        self.assertEqual(tool.run(7), self.runs[7])


if __name__ == "__main__":
    unittest.main()
