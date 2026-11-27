# Future Edition Toolkit: item contract

Each toolkit item is one self-contained contribution aimed at **future editions** of the Virtual Embryo Challenge: an annual benchmark that asks for predicted single-cell and 3D spatial-transcriptomics embryos at unseen stages, at extrapolated stages, and under perturbations. Each item must stand on its own. A reader should be able to land on its README, run it in under a minute, and learn or gain something they couldn't before.

## Layout

```
future-edition/<area>/<NNN>-<slug>/
    tool.py        # importable functions + CLI: python3 future-edition/<area>/<NNN>-<slug>/tool.py --seed 7
    test_tool.py   # unittest; run from repo root: python3 -m unittest discover -s future-edition/<area>/<NNN>-<slug> -p 'test_*.py'
    README.md      # the write-up (see below)
    meta.json      # {"id": "NNN", "slug": ..., "area": ..., "title": ..., "kind": "build"|"teach", "summary": "2-3 sentences", "run": "<command>"}
```

`NNN` is the global three-digit id assigned to your area (for example 041–060).

## Hard rules

1. **Dependencies.** Python 3.10+ standard library plus NumPy only. No SciPy, pandas, anndata or network access. If you need h5ad, implement the minimal part yourself or work on NumPy arrays and document the mapping.
2. **Data.** Synthetic data generated in-code with `np.random.default_rng(seed)`. Do not use or read the challenge's hidden or released data. Do not call any challenge API, use API keys, or submit anything.
3. **Determinism.** `--seed` controls everything. The CLI prints a single JSON object (`json.dumps(..., indent=2, allow_nan=False)`) to stdout.
4. **Honesty.**
   - Do not claim to reproduce the official scorer. Where you implement a metric *in the style of* the published veckit metrics (github.com/aristoteleo/veckit), say "illustrative reimplementation; check veckit for the official definition".
   - No team names, real accounts or accusations anywhere. Leaderboard and integrity items use invented teams.
   - Do not claim scores, reach, endorsement or awards.
5. **Distinct.** Each item solves a different problem. Two items that differ only by a parameter count as one item. Do not duplicate the 20 existing repo lessons:
   - count recovery after normalisation
   - stochastic rounding
   - clipping bias
   - zero-tie activation
   - normalisation/mixing order
   - negative unbiased MMD
   - fixed-kNN scale
   - PCA eigengap
   - proper rotation (determinant)
   - growth law midpoints
   - crop RMS
   - common-shift confounding
   - proxy rank reversal
   - specimen holdout
   - method-family dependence
   - Simpson composition
   - semantic array hash
   - unmeasured vs zero gene
   - gene vs spatial structure
6. **Tested.**
   - `test_tool.py` asserts the *mechanism* (properties, invariants, known closed-form answers) across several seeds, not just "it runs".
   - All tests must pass with `~/.venvs/vec/bin/python`.
   - Keep the runtime per item under about 10 s.
7. **Real outputs.** The "Reference output" block in the README must be pasted from actually running the CLI with `--seed 7`. Never type it by hand.

## README template

```markdown
# Toolkit NNN — <Title, a plain statement of the problem or tool>

**Area:** <area name> · **Kind:** build|teach · **Runtime:** <~N s> · **Dependencies:** NumPy

<2–4 sentences: the problem a future participant or organiser hits, and what this item gives them.>

## Why it matters for the next edition
<concrete, specific; tie to the challenge's task types (temporal scRNA, 3D MERFISH heart/embryo interp/extrap, perturbation) without using hidden data>

## What the tool does
<method, with the key formula(s)>

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/<area>/<NNN>-<slug>/tool.py --seed 7

## Reference output (seed 7)
    <pasted JSON>

## Reading the result
<what the numbers show>

## Use it on your own predictions
<how to plug in real arrays; the function signature(s)>

## Limits
<honest scope limits>

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
```

Write in plain, direct English. Keep it short where it can be short and complete where it needs to be. No marketing language.
