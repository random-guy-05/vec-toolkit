# VEC Toolkit

Check a [Virtual Embryo Challenge](https://virtualembryo.ai/challenge) prediction before uploading it, or try a method on synthetic data. These are independent community tools. The challenge organisers publish the rules and official scores.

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

| Project | What it does |
|---|---|
| [`metriclens`](tools/metriclens) | Break down a score by metric |
| [`bootstrap`](tools/bootstrap) | Estimate uncertainty in local scores |
| [`splitforge`](tools/splitforge) | Build validation splits and check for leakage |
| [`spatialqc`](tools/spatialqc) | Check spatial predictions for T2 and T3 |
| [`slim`](tools/slim) | Reduce H5AD size while retaining scorer inputs |
| [`collapsecheck`](tools/collapsecheck) | Detect repeated cells and mode collapse |
| [`determinism`](tools/determinism) | Compare repeated exports of the same predictions |
| [`envcheck`](tools/envcheck) | Check installed packages and environment settings |
| [`profile`](tools/profile) | Measure scoring time and peak memory |
| [`methodcard`](tools/methodcard) | Document methods, data provenance and disclosures |
| [`score-delta`](tools/score-delta) | Compare scores by metric |
| [`runlog`](tools/runlog) | Keep an append-only log of runs and submissions |
| [`samplecheck`](tools/samplecheck) | Check how scores change with the number of predicted cells |
| [`p3-freeze`](tools/p3-freeze) | Hash final submissions and track P3 slots |
| [`panelguard`](tools/panelguard) | Check gene membership and order before making repairs |
| [`logcheck`](tools/logcheck) | Flag raw counts and possible normalization errors |
| [`diff`](tools/diff) | Compare prediction files using the scorer’s conventions |
| [`batchrank`](tools/batchrank) | Rank model runs and compare their stability |
| [`replicate-range`](tools/replicate-range) | Measure variation across T3 replicates |
| [`cohort-audit`](tools/cohort-audit) | Summarize cell composition and cohort coverage from AnnData metadata |
| [`resource-link-audit`](tools/resource-link-audit) | Check public links in JSON catalogs |
| [`reprobox`](tools/reprobox) | Run the tools in Docker or a dev container |

## Guides, cheat sheets and workshops

| Project | What it does |
|---|---|
| [`multilingual-starter`](guides/multilingual-starter) | Follow a first submission in one of nine languages |
| [`visual-cheatsheets`](guides/visual-cheatsheets) | Look up tasks, splits, metrics and deadlines |
| [`metric-cards`](guides/metric-cards) | Check a metric definition |
| [`failure-gallery`](guides/failure-gallery) | Identify common model and submission errors |
| [`p3-survival-guide`](guides/p3-survival-guide) | Prepare a final submission |
| [`r-data-tour`](guides/r-data-tour) | Inspect H5AD files with R and Bioconductor |
| [`reliability-lab`](guides/reliability-lab) | Run 20 synthetic examples in 15 languages. Translations are machine-assisted and lack native-speaker review. |
| [`workshop-kit`](guides/workshop-kit) | Lead an introductory workshop |
| [`workshop-series`](guides/workshop-series) | Teach three workshops in multiple languages |

## Browser apps

Run the following command from the repository root, then open the [local app directory](http://127.0.0.1:8000/web/). The directory links below show the source files on GitHub.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

| Project | What it does |
|---|---|
| [`participation-workbench`](web/participation-workbench) | Plan a submission offline · [HTML source](web/participation-workbench/docs/index.html) |
| [`pathway-builder`](web/pathway-builder) | Find resources by task and language · [HTML source](web/pathway-builder/index.html) |
| [`rule-scenario-trainer`](web/rule-scenario-trainer) | Practice applying eligibility and submission rules · [HTML source](web/rule-scenario-trainer/index.html) |
| [`resource-navigator`](web/resource-navigator) | Search community resources · [HTML source](web/resource-navigator/index.html) |
| [`p3-attempt-ledger`](web/p3-attempt-ledger) | Track scored P3 submissions separately from format checks |

Run `python3 web/check_links.py` to validate local page and catalog links without a network connection.

## HPC job templates

| Project | What it does |
|---|---|
| [`slurm-starter`](hpc/slurm-starter) | Schedule jobs with Slurm |
| [`pbs-lsf-starter`](hpc/pbs-lsf-starter) | Schedule jobs with PBS Professional or IBM Spectrum LSF |

## Using a tool

Each Python tool is an independent package:

```bash
cd tools/slim
pip install -e '.[dev]'
pytest
```

### Check all Python packages

From the repository root in a fresh Python 3.13 virtual environment, run

```bash
python -m pip install pytest $(for file in tools/*/pyproject.toml; do dirname "$file"; done)
python tools/check_packages.py
```

Each package runs in a separate process so identically named tests stay independent. Pass folder names to check a subset, for example `python tools/check_packages.py bootstrap profile`. The scorer packages use scikit-learn below 1.8 to retain the interface tested with veckit 0.1.2. If the operating system restricts process listing, the profiler can only count memory it has permission to observe.

## Licensing

Every project keeps its own `LICENSE` file (all MIT). See each folder for the copyright line that applies.

