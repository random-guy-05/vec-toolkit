# Open Methods Kit item contract

The Open Methods Kit contains 200 self-contained NumPy examples of established methods for single-cell, spatial and developmental biology. Each example explains how to adapt the method to real arrays or use a production library when the data grow.

The kit is for students and researchers building models of cells, tissues or development for their own projects.

## Layout

```
methods-kit/<area>/<NNN>-<slug>/
    tool.py        # importable functions + CLI: python3 methods-kit/<area>/<NNN>-<slug>/tool.py --seed 7
    test_tool.py   # unittest; run from repo root: python3 -m unittest discover -s methods-kit/<area>/<NNN>-<slug> -p 'test_*.py'
    README.md      # the write-up (see below)
    meta.json      # {"id": "NNN", "slug": ..., "area": ..., "title": ..., "kind": "build"|"teach", "summary": "2-3 sentences", "run": "<command>"}
```

`NNN` is the three-digit id assigned in PLAN.md. Keep the title from PLAN.md (you may tighten its wording slightly, but keep the same method).

## Hard rules

1. **Dependencies.** Python 3.10+ standard library plus NumPy only. No SciPy, pandas, scikit-learn, anndata or network access. Implement what you need (for example a small eigen-solver call via `np.linalg`, a Newton step, a tiny MLP with manual backprop).
2. **Data.** Synthetic data generated in-code with `np.random.default_rng(seed)`. Never read any challenge data, call any API, or use keys.
3. **Determinism.** `--seed` controls everything. The CLI prints one JSON object (`json.dumps(..., indent=2, allow_nan=False)`) to stdout.
4. **Scope.** Give each example an independent research question and explain where the method transfers. Use measurements, models and assumptions that readers can reproduce from the example alone.
5. **Credit the method honestly.** Name the method and its originating paper in a "Background" line (author, year, venue; no links needed). Say "a minimal NumPy implementation of the idea in X" rather than claiming equivalence with the published software. Do not claim novelty, reach, endorsement or awards.
6. **Distinct.** Check the existing catalog and examples before adding an item. Give each method its own runnable implementation and analysis goal.
7. **Tested.** `test_tool.py` asserts the *mechanism* across several seeds: known closed-form answers, recovery of planted structure, invariances, monotone behaviour, or agreement with a brute-force reference. "It runs" is not a test. All tests must pass with `~/.venvs/vec/bin/python`. Keep runtime per item under about 10 s (CLI and tests each).
8. **Real outputs.** Put the line `<!-- REFERENCE_OUTPUT -->` under "## Reference output (seed 7)" and run `~/.venvs/vec/bin/python methods-kit/fill_outputs.py methods-kit/<area>/<NNN>-<slug>` from the repo root to paste the real output. Never type output by hand. If the prose in "Reading the result" cites numbers, they must match the real output.

## README template

```markdown
# Methods Kit NNN — <Title>

**Area:** <area name> · **Kind:** build|teach · **Runtime:** <~N s> · **Dependencies:** NumPy

<2–4 sentences: what the method is for and what this item gives the reader.>

**Background:** <method name; originating paper(s), e.g. "Hafemeister & Satija, Genome Biology 2019">

## Where it helps
<concrete research uses: which kinds of data and questions (scRNA time courses, imaging-based spatial data, 3D embryos, perturbation screens, lineage data...), and how it carries into a reader's own project>

## How it works
<the method, with the key formula(s) and the choices that matter>

## Run

From the repository root, install NumPy and run the example.

    python3 -m pip install -r methods-kit/requirements.txt
    python3 methods-kit/<area>/<NNN>-<slug>/tool.py --seed 7

## Reference output (seed 7)
<!-- REFERENCE_OUTPUT -->

## Reading the result
<what the numbers show, matching the real output>

## Use it in your own project
<function signatures, expected array shapes, how to adapt it; which production library to move to when data get large (name it plainly)>

## Limits
<honest scope limits>

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
```

Write in plain, direct English. Short where it can be short, complete where it needs to be. No marketing language.
