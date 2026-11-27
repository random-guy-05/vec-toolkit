"""Build future-edition/README.md and future-edition/catalog.json from every item's meta.json.

Usage: python3 future-edition/build_index.py
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = 'https://github.com/random-guy-05/vec-toolkit'
AREAS = [
    ('validation', 'Local validation and score prediction',
     'Calibrate local proxies on known anchors, report honest errors, and decide what to submit.'),
    ('metrics', 'Metric reimplementations and their behaviour',
     'Illustrative versions of distribution, spatial, shape and DE metrics, and what each can and cannot see.'),
    ('benchmark-design', 'Benchmark robustness and scorer design',
     'Design issues for organisers, each with a synthetic demonstration and a recommended mitigation.'),
    ('leaderboard', 'Leaderboard analytics and integrity',
     'Rank stability, board agreement and evidence-graded integrity checks, all on invented leaderboards.'),
    ('io', 'Submission tooling and data hygiene',
     'Validators, panel alignment, subsampling, unit checks and a one-command pre-submission checklist.'),
    ('geometry', '3D spatial geometry',
     'Alignment, registration, volume, occupancy, optimal transport and growth tools for 3D cell clouds.'),
    ('baselines', 'Temporal and perturbation baselines',
     'Runnable baselines for interpolation, extrapolation and knockout transfer, scored against synthetic truth.'),
    ('statistics', 'Statistics and experimental design',
     'Sound testing, intervals, power and tuning practice for noisy proxies and limited submissions.'),
    ('reproducibility', 'Agent-track reproducibility and engineering',
     'Seeding, manifests, locked prompts, provenance, leakage scans and byte-identical rebuild checks.'),
    ('onboarding', 'Onboarding tutorials and biology primers',
     'Walkthroughs and accurate, modest biology primers that get a newcomer to a first sound submission.'),
]


def items():
    out = []
    for area, _, _ in AREAS:
        for meta in sorted((ROOT / area).glob('[0-9][0-9][0-9]-*/meta.json')):
            m = json.loads(meta.read_text())
            d = meta.parent
            rel = d.relative_to(ROOT.parent).as_posix()
            files = sorted(p for p in d.iterdir() if p.is_file() and p.suffix in ('.py', '.md', '.json'))
            digest = hashlib.sha256()
            for p in files:
                digest.update(p.name.encode() + b'\0' + p.read_bytes())
            out.append(dict(
                id=str(m['id']).zfill(3), area=area, title=m['title'], kind=m['kind'], summary=m['summary'],
                path=rel, url=f'{REPO}/tree/main/{rel}', readme_url=f'{REPO}/blob/main/{rel}/README.md',
                run=f'python3 {rel}/tool.py --seed 7',
                test=f"python3 -m unittest discover -s {rel} -p 'test_*.py'",
                sha256=digest.hexdigest(),
            ))
    return out


def application(it, area_name):
    return dict(
        application_title=f"Future Edition Toolkit {it['id']} — {it['title']}",
        application_description=(
            f"{it['summary']} Part of the Future Edition Toolkit ({area_name}), a set of self-contained items for "
            "the next Virtual Embryo Challenge; this item has its own code, mechanism tests and a write-up with real "
            "reference output. NumPy only, synthetic data only: it reads no challenge data, calls no API, and is not "
            "the official scorer. Independent community work; no endorsement, score improvement or award is claimed."),
        application_run=(
            f"git clone {REPO}.git && cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt; "
            f"then run: {it['run']} (prints the JSON shown in the README); tests: {it['test']}"),
    )


def main():
    its = items()
    names = {a: n for a, n, _ in AREAS}
    catalog = [dict(it, **application(it, names[it['area']])) for it in its]
    (ROOT / 'catalog.json').write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n')
    lines = [
        '# Future Edition Toolkit', '',
        f'{len(its)} self-contained items for participants and organisers of the next Virtual Embryo Challenge. '
        'Each item is a folder with a runnable tool, mechanism tests, a write-up and its real seed-7 output.', '',
        'Everything runs on Python 3.10+ and NumPy, on synthetic data. No item reads challenge data, calls a '
        'challenge API, or claims to reproduce the official scorer '
        '([veckit](https://github.com/aristoteleo/veckit) holds the official metric code). Independent community '
        'work; no affiliation or endorsement.', '',
        '## Start', '',
        '```sh',
        f'git clone {REPO}.git',
        'cd vec-toolkit',
        'python3 -m venv .venv && . .venv/bin/activate',
        'python3 -m pip install -r future-edition/requirements.txt',
        f"python3 {its[0]['path']}/tool.py --seed 7",
        'python3 future-edition/run_all.py          # every item: CLI + tests',
        '```', '',
        'Item contract: [CONTRACT.md](CONTRACT.md).', '',
    ]
    for area, name, blurb in AREAS:
        sub = [it for it in its if it['area'] == area]
        lines += [f'## {name} ({sub[0]["id"]}–{sub[-1]["id"]})', '', blurb, '']
        lines += [f"- **{it['id']}** [{it['title']}]({it['path'].split('/', 1)[1]}/README.md) · {it['kind']}"
                  for it in sub]
        lines.append('')
    (ROOT / 'README.md').write_text('\n'.join(lines))
    print(f'indexed {len(its)} items')


if __name__ == '__main__':
    main()
