import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AREAS = ('preprocessing', 'representation', 'cell-states', 'dynamics', 'spatial-methods', 'generative', 'perturbation-modelling', 'gene-networks', 'developmental-models', 'generalization')

ITEM_FILES = ('meta.json', 'test_tool.py', 'tool.py')
AREA_SIZE = 20


def item_directories(areas=()):
    """Return each requested group's complete, validated set of item folders."""
    unknown = set(areas) - set(AREAS)
    if unknown:
        raise ValueError(f"Unknown areas {', '.join(sorted(unknown))}")

    directories = []
    for i, area in enumerate(AREAS):
        if areas and area not in areas:
            continue
        folder = ROOT / area
        dirs = sorted(p for p in folder.glob('[0-9][0-9][0-9]-*') if p.is_dir())
        expected = [f'{n:03d}' for n in range(i * AREA_SIZE + 1, (i + 1) * AREA_SIZE + 1)]
        if [p.name[:3] for p in dirs] != expected:
            raise ValueError(f'{area} must have exactly one folder for each ID from {expected[0]} to {expected[-1]}')
        for directory in dirs:
            missing = [name for name in ITEM_FILES if not (directory / name).is_file()]
            if missing:
                raise ValueError(f"{directory.relative_to(ROOT)} is missing {', '.join(missing)}")
        directories.extend(dirs)
    return directories


def items():
    out = []
    for directory in item_directories():
        meta = json.loads((directory / 'meta.json').read_text(encoding='utf-8'))
        number, slug = directory.name.split('-', 1)
        area = directory.parent.name
        rel = directory.relative_to(ROOT.parent).as_posix()
        run = f'python3 {rel}/tool.py --seed 7'
        if (str(meta['id']).zfill(3), meta['slug'], meta['area'], meta['run']) != (number, slug, area, run):
            raise ValueError(f'{rel}/meta.json has an ID, slug, area or run command that does not match its path')
        if meta['kind'] not in ('build', 'teach') or not all(meta[key].strip() for key in ('title', 'summary')):
            raise ValueError(f'{rel}/meta.json must have a title, a summary and a valid kind')
        digest = hashlib.sha256()
        for name in ITEM_FILES:
            digest.update(name.encode() + b'\0' + (directory / name).read_bytes())
        out.append(dict(
            id=number, area=area, title=meta['title'], kind=meta['kind'], summary=meta['summary'],
            path=rel, run=run,
            test=f"python3 -m unittest discover -s {rel} -p 'test_*.py'",
            sha256=digest.hexdigest(),
        ))
    return out


if __name__ == "__main__":
    catalog = items()
    (ROOT / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
