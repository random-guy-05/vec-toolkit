import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CatalogTests(unittest.TestCase):
    def test_catalog_covers_all_lessons(self):
        items = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
        languages = {"en"}
        self.assertEqual(languages, {row["language"] for row in items})
        self.assertEqual({ROOT / row["path"] for row in items}, set((ROOT / "resources").rglob("*.md")))
        for row in items:
            with self.subTest(lesson=row["id"]):
                data = (ROOT / row["path"]).read_bytes()
                self.assertEqual(row["sha256"], hashlib.sha256(data).hexdigest())
                anchor = f"lesson-{row['topic']:02d}"
                self.assertTrue(row["url"].endswith(f"/{row['path']}#{anchor}"))
                self.assertEqual(data.decode().count(f'<a id="{anchor}"></a>'), 1)
                self.assertIn(row["title"], data.decode())
