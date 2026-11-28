"""Build methods-kit/README.md and methods-kit/catalog.json from every item's meta.json.

Usage: python3 methods-kit/build_index.py
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AREAS = [
    ('preprocessing', 'Count preprocessing and data correction',
     'Normalisation, feature selection, droplet and doublet handling, batch correction and imaging-specific corrections.'),
    ('representation', 'Embeddings and manifold learning',
     'Matrix factorisations, neighbour graphs, nonlinear embeddings and how to judge what an embedding preserves.'),
    ('cell-states', 'Clustering and annotation',
     'Community detection, model-based clustering, marker ranking, label transfer and valid inference after clustering.'),
    ('dynamics', 'Trajectories, velocity and fate',
     'Pseudotime, RNA velocity, optimal transport over time, lineage reconstruction and stochastic transcription.'),
    ('spatial-methods', 'Spatial statistics and tissue structure',
     'Point-pattern statistics, spatially variable genes, niches, deconvolution, cell-cell communication and spatial domains.'),
    ('generative', 'Generative models of cells',
     'Count likelihoods, simulators, latent-variable models, flows, diffusion and score models, all small enough to read.'),
    ('perturbation-modelling', 'Perturbation effects and uncertainty',
     'Measurement analysis, donor-level inference, combination effects and comparisons across independent cohorts.'),
    ('gene-networks', 'Regulatory networks',
     'Network inference, evaluation against ground truth, circuit dynamics and network analysis.'),
    ('developmental-models', 'Mechanistic models of development',
     'Morphogen gradients, pattern formation, segmentation, cell sorting, clonal dynamics and tissue mechanics.'),
    ('generalization', 'Making models transfer',
     'Shift detection, conformal uncertainty, domain adaptation, open-set rejection and learning curves.'),
]

ITEM_FILES = ('README.md', 'meta.json', 'test_tool.py', 'tool.py')
AREA_SIZE = 20


def item_directories(areas=()):
    """Return each requested group's complete, validated set of item folders."""
    unknown = set(areas) - {name for name, _, _ in AREAS}
    if unknown:
        raise ValueError(f"Unknown areas {', '.join(sorted(unknown))}")

    directories = []
    for i, (area, _, _) in enumerate(AREAS):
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
            path=rel, readme=f'{rel}/README.md', run=run,
            test=f"python3 -m unittest discover -s {rel} -p 'test_*.py'",
            sha256=digest.hexdigest(),
        ))
    return out


def main():
    its = items()
    (ROOT / 'catalog.json').write_text(json.dumps(its, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    lines = [
        '# Open Methods Kit', '',
        f'{len(its)} small, self-contained implementations of methods for single-cell, spatial and developmental biology. '
        'Each item is a folder with a runnable NumPy tool, tests of the mechanism, a write-up and its real seed-7 output, '
        'written so you can copy it into your own project or build on it.', '',
        'The examples run on Python 3.10+ and NumPy using synthetic data. The write-ups cite the underlying methods '
        'and describe the assumptions and array shapes to check before adapting them to your data.', '',
        '## Start', '',
        '```sh',
        'python3 -m venv .venv && . .venv/bin/activate',
        'python3 -m pip install -r methods-kit/requirements.txt',
        f"python3 {its[0]['path']}/tool.py --seed 7",
        'python3 methods-kit/run_all.py          # every item: CLI + tests',
        '```', '',
        'Add `--check-reference` to compare the saved JSON with a fresh run. The references were generated '
        'with Python 3.12 and NumPy 2.3.5. Floating-point results can vary with the NumPy build.', '',
        '[Catalog (JSON)](catalog.json) · [License (MIT)](LICENSE) · [Item contract](CONTRACT.md)', '',
    ]
    for area, name, blurb in AREAS:
        sub = [it for it in its if it['area'] == area]
        lines += [f'## {name} ({sub[0]["id"]}–{sub[-1]["id"]})', '', blurb, '']
        lines += [f"- **{it['id']}** [{it['title']}]({it['path'].split('/', 1)[1]}/README.md) · {it['kind']}"
                  for it in sub]
        lines.append('')
    (ROOT / 'README.md').write_text('\n'.join(lines), encoding='utf-8')
    print(f'indexed {len(its)} items')


if __name__ == '__main__':
    main()
