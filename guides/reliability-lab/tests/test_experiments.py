import hashlib
import re
import json
from pathlib import Path
import sys
import unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from experiments import experiment, norm, recover, ranks, rho


class MechanismTests(unittest.TestCase):
    def test_declared_mechanisms_across_seeds(self):
        for seed in (0, 1, 7, 42, 2026):
            for lesson in range(1, 21):
                with self.subTest(seed=seed, lesson=lesson):
                    out = experiment(lesson, seed)
                    self.assertIsInstance(out, dict)
                    self.assertTrue(out)
                    self.assertEqual(json.loads(json.dumps(out, allow_nan=False)), out)

    def test_count_normalization_nonidentifiability(self):
        np.testing.assert_allclose(
            norm(np.array([[1.0, 2.0, 4.0]])), norm(np.array([[9.0, 18.0, 36.0]]))
        )

    def test_missing_single_molecule_is_not_exact_recovery(self):
        x = np.array([[3.0, 6.0, 12.0]])
        self.assertFalse(np.array_equal(recover(norm(x)), x))

    def test_rank_ties_use_average(self):
        np.testing.assert_allclose(ranks([3, 1, 1, 2]), [3, 0.5, 0.5, 2])

    def test_rank_invariance_to_monotone_transform(self):
        self.assertAlmostEqual(rho([1, 2, 2, 4], [1, 4, 4, 16]), 1)

    def test_constant_rank_has_no_correlation(self):
        self.assertIsNone(rho([2, 2, 2], [1, 2, 3]))

    def test_diagonal_correction_can_make_estimate_negative(self):
        out = experiment(7)
        self.assertLess(out["unbiased_mmd_squared"], 0)
        self.assertGreaterEqual(out["biased_mmd_squared"], 0)

    def test_positive_type_effects_can_have_negative_aggregate(self):
        out = experiment(17)
        self.assertTrue(all(b > a for a, b in zip(out["type_means_before"], out["type_means_after"])))
        self.assertLess(out["aggregate_after"], out["aggregate_before"])

    def test_invalid_lesson_fails(self):
        with self.assertRaises(ValueError):
            experiment(0)

    def test_seed7_reference_reproduces_with_numeric_tolerance(self):
        reference = json.loads((ROOT / "examples/expected_seed7.json").read_text())

        def compare(a, b):
            if isinstance(a, dict):
                self.assertEqual(set(a), set(b))
                for k in a:
                    compare(a[k], b[k])
            elif isinstance(a, list):
                self.assertEqual(len(a), len(b))
                for x, y in zip(a, b):
                    compare(x, y)
            elif isinstance(a, float):
                self.assertAlmostEqual(a, b, places=8)
            else:
                self.assertEqual(a, b)

        for i in range(1, 21):
            compare(experiment(i), reference[f"{i:02d}"])


class ResourceTests(unittest.TestCase):
    def test_guide(self):
        path = ROOT / "resources/en.md"
        self.assertEqual(list(path.parent.rglob("*.md")), [path])
        data = path.read_bytes()
        text = data.decode()
        self.assertGreater(len(data), 1200)
        self.assertEqual(text.count("```json"), 20)
        for target in re.findall(r"\]\(([^)]+)\)", text):
            if not target.startswith(("http:", "https:", "#")):
                self.assertTrue((path.parent / target).exists(), target)

    def test_catalog(self):
        items = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(sorted(row["topic"] for row in items), list(range(1, 21)))
        self.assertEqual(len({row["id"] for row in items}), 20)
        data = (ROOT / "resources/en.md").read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        text = data.decode()
        for row in items:
            with self.subTest(lesson=row["id"]):
                anchor = f"lesson-{row['topic']:02d}"
                self.assertEqual(row["language"], "en")
                self.assertEqual(row["path"], "resources/en.md")
                self.assertEqual(row["sha256"], digest)
                self.assertTrue(row["url"].endswith(f"/{row['path']}#{anchor}"))
                self.assertEqual(text.count(f'<a id="{anchor}"></a>'), 1)
                self.assertIn(row["title"], text)
                self.assertIn(row["command"], text)


if __name__ == "__main__":
    unittest.main()
