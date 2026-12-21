# VEC Toolkit

Independent tools for the [Virtual Embryo Challenge](https://virtualembryo.ai/challenge).

| Task | Tools |
| --- | --- |
| Inspect an H5AD file in R | [Data tour](guides/r-data-tour/) · [Inspector](guides/r-data-tour/scripts/inspect_h5ad.R) |
| Check a submission | [Gene order](tools/panelguard/) · [Normalization](tools/logcheck/) · [Spatial coordinates](tools/spatialqc/) |
| Compare two predictions | [File differences](tools/diff/) · [Score changes](tools/score-delta/) · [Paired bootstrap](tools/bootstrap/) |
| Find a guide | [Nine languages](guides/multilingual-starter/) · [Workshops](#guides-cheat-sheets-and-workshops) · [Browser apps](#browser-apps) |
| Submit a cluster job | [Slurm](hpc/slurm-starter/) · [PBS and LSF](hpc/pbs-lsf-starter/) |

## NumPy examples

The [Open Methods Kit](methods-kit/) covers single-cell analysis, spatial statistics and development. The [Future Edition Toolkit](future-edition/) covers benchmark design, validation and scoring. Each collection has 200 examples with synthetic inputs and tests.

To compare three ways of normalizing cell counts, run these commands from the repository root with Python 3.10 or later.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/001-size-factors-compared/tool.py --seed 7
```

## Python tools

[Scoring reference](tools/challenge-reference.md) · [Tests](tools/CONTRIBUTING.md) · [Release history](tools/CHANGELOG.md)

Each [tool](tools/) installs separately. To test the H5AD file reducer, run

```sh
cd tools/slim
python -m pip install -e '.[dev]'
pytest
```

### Check all Python packages

From the repository root in a fresh Python 3.13 virtual environment, run

```bash
python -m pip install pytest $(for file in tools/*/pyproject.toml; do dirname "$file"; done)
python tools/check_packages.py
```

Each package runs in a separate process so identically named tests stay independent. Pass folder names to check a subset, for example `python tools/check_packages.py bootstrap profile`. The scorer packages use scikit-learn below 1.8 to retain the interface tested with veckit 0.1.2. If the operating system restricts process listing, the profiler can only count memory it has permission to observe.

## Guides, cheat sheets and workshops

[All guides](guides/) · [Workshop materials](guides/workshop-kit/) · [Metric cards](guides/metric-cards/) · [Failure examples](guides/failure-gallery/) · [Reliability lab](guides/reliability-lab/)

The reliability lab includes 20 lessons in 15 languages. Translations are machine-assisted and lack native-speaker review.

## Browser apps

From the repository root, start a local server and open the [app directory](http://127.0.0.1:8000/web/).

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Run `python3 web/check_links.py` to check local pages and catalog links.

## Licensing

Each project has its own MIT license and copyright notice.
