"""Ensure edits to translated lessons and their catalog stay together."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CatalogTests(unittest.TestCase):
    def test_catalog_covers_all_lessons(self):
        items = json.loads((ROOT / 'catalog.json').read_text(encoding='utf-8'))
        paths = {ROOT / row['path'] for row in items}
        self.assertEqual(len(items), len(paths))
        self.assertEqual(paths, set((ROOT / 'resources').glob('*/*.md')))
        for row in items:
            with self.subTest(lesson=row['id']):
                text = (ROOT / row['path']).read_text(encoding='utf-8')
                digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
                self.assertEqual(row['sha256'], digest)
                self.assertTrue(row['url'].endswith('/guides/reliability-lab/' + row['path']))
