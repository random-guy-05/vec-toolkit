# Toolkit 057 — Gene-panel mismatch policy: which rule for missing genes removes the incentive to omit?

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When the total skill is an average over an official gene panel, what the scorer does with a gene that is absent from a submission is a design choice with consequences. This item compares three policies, and shows what matching columns by position rather than by name does to a shuffled file.

## Why it matters for the next edition
Different stages and platforms (scRNA, MERFISH) have different measured panels, and participants may submit a subset. A policy that averages over present genes only rewards dropping the genes a participant expects to do badly on. A policy that ties the score to the declared panel removes that incentive.

## What the tool does
Per-gene skill is `50 + 50 (f_g - e_g) / (f_g - c_g)` with floor error `f_g`, ceiling error `c_g` and error `e_g`. `panel_score(pred, names, truth, truth_names, floor_err, ceil_err, policy, match)` averages over the official panel. For a missing gene:
- `drop`: skip it (average over present genes only);
- `zero_fill`: score an all-zero prediction for that gene;
- `floor_fill`: give it the floor skill 50.
`match="name"` or `"position"` chooses how columns are aligned. `run_demo(seed)` builds 60 genes with some hard genes, then lets a participant drop genes using a noisy local view of their own per-gene skill.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/057-gene-panel-mismatch-policy/tool.py --seed 7

## Reference output (seed 7)
    {
      "policies": {
        "drop": {
          "full_panel": 79.398,
          "drop_below_own_median": 97.112,
          "drop_below_own_floor": 88.179,
          "gain_from_median_pruning": 17.714
        },
        "zero_fill": {
          "full_panel": 79.398,
          "drop_below_own_median": -71.802,
          "drop_below_own_floor": 14.496,
          "gain_from_median_pruning": -151.2
        },
        "floor_fill": {
          "full_panel": 79.398,
          "drop_below_own_median": 73.556,
          "drop_below_own_floor": 80.543,
          "gain_from_median_pruning": -5.842
        }
      },
      "column_matching_on_shuffled_file": {
        "by_name": 79.398,
        "by_position": -109.97
      },
      "genes_dropped": {
        "full_panel": 0,
        "drop_below_own_median": 30,
        "drop_below_own_floor": 12
      }
    }

## Reading the result
- Full panel: 79.398 under every policy (they only differ for missing genes).
- `drop`: dropping the 30 genes below the participant's own median skill raises the score to 97.112 (+17.714). Dropping the 12 genes below the floor gives 88.179. A clear incentive to omit.
- `zero_fill`: the same pruning gives -71.802 (-151.2); omission is punished hard. The penalty depends on each gene.s mean (an all-zero column is not a neutral prediction), so treat it as a deterrent, not a calibrated penalty.
- `floor_fill`: pruning by median loses (73.556, -5.842), so there is no gain from omitting genes that would have scored above the floor. A small incentive remains for genes that would score below the floor: omitting those 12 gives 80.543 against 79.398 (+1.145).
- Matching by position scores a shuffled file at -109.97, against 79.398 matched by name.

Mitigation for organisers: score on the declared panel, not on the intersection; match by gene name (never by position) and reject duplicates; choose floor-fill or a stronger penalty for missing genes, or reject incomplete files outright; and report which genes were missing. If an unmeasured gene must be distinguished from a zero (see the existing lessons), declare it in the panel metadata.

## Use it on your own scorer / predictions
    from tool import panel_score
    s = panel_score(pred, pred_gene_names, truth, official_gene_names, floor_err, ceil_err, policy="floor_fill")
`floor_err` and `ceil_err` are per-gene error vectors in the order of `official_gene_names`.

## Limits
- Squared error per gene; real metrics are often not per-gene decomposable.
- The participant's "own view" of per-gene skill is the true one plus a small noise; real self-assessment is noisier.
- The policies are the ones tested, not the full space (for example weighting genes by panel importance).

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
