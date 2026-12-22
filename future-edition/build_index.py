import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = 'https://github.com/random-guy-05/vec-toolkit'
AREAS = ('validation', 'metrics', 'benchmark-design', 'leaderboard', 'io', 'geometry', 'baselines', 'statistics', 'reproducibility', 'onboarding')

def items():
    out = []
    for area in AREAS:
        for meta in sorted((ROOT / area).glob('[0-9][0-9][0-9]-*/meta.json')):
            m = json.loads(meta.read_text())
            d = meta.parent
            rel = d.relative_to(ROOT.parent).as_posix()
            files = sorted(p for p in d.iterdir() if p.is_file() and p.suffix in ('.py', '.md', '.json'))
            if area == "baselines":
                files.insert(0, d.parent / "devsim.py")
            digest = hashlib.sha256()
            for p in files:
                digest.update(p.name.encode() + b'\0' + p.read_bytes())
            out.append(dict(
                id=str(m['id']).zfill(3), area=area, title=m['title'], kind=m['kind'], summary=m['summary'],
                path=rel, url=f'{REPO}/tree/main/{rel}',
                run=f'python3 {rel}/tool.py --seed 7',
                test=f"python3 -m unittest discover -s {rel} -p 'test_*.py'",
                sha256=digest.hexdigest(),
            ))
    return out


if __name__ == "__main__":
    catalog = items()
    (ROOT / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
