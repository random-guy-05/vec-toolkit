# Methods Kit 121 — Assigning guides to cells with a two-component count mixture

**Area:** Perturbation modelling · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Every cell in a Perturb-seq or CROP-seq screen has some UMIs for guides it does not carry, from ambient RNA and barcode swapping. A fixed UMI cut-off therefore either admits false assignments or drops real cells. This item fits a two-component Poisson mixture per guide and returns a posterior probability that each cell really carries the guide.

**Background:** a minimal NumPy implementation of count-mixture guide calling, in the spirit of the guide-assignment steps used in Perturb-seq pipelines (Dixit et al., Cell 2016; Norman et al., Science 2019). It is not a copy of any published software.

## Where it helps
Any pooled CRISPR screen read out by single-cell RNA-seq, with guide UMIs captured in a separate library or as expressed barcodes. Good guide calls are the first step of everything downstream: effect sizes, escape detection and multi-guide models all inherit their errors. The mixture adapts to each guide's own ambient level, which differs a lot between guides.

## How it works
For one guide, counts y_i follow (1 - pi) Poisson(s_i * lam_bg) + pi Poisson(s_i * lam_sig), where s_i is a per-cell exposure such as scaled library size. EM alternates two steps. The E-step computes the posterior r_i that cell i is in the signal component. The M-step sets pi = mean(r), lam_sig = sum(r y) / sum(r s) and lam_bg = sum((1-r) y) / sum((1-r) s). The log-likelihood never decreases. A cell is called positive when r_i > 0.5 (change the threshold to trade precision against recall). Multiplying all exposures by a constant rescales both rates and leaves the posteriors unchanged.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/121-guide-assignment-count-mixture/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "121-guide-assignment-count-mixture",
      "seed": 7,
      "n_cells": 4000,
      "mixture": {
        "precision": 0.9978,
        "recall": 0.996
      },
      "threshold_ge_1_umi": {
        "precision": 0.1675,
        "recall": 1.0
      },
      "threshold_ge_5_umi": {
        "precision": 0.5893,
        "recall": 0.9993
      },
      "threshold_ge_10_umi": {
        "precision": 0.9828,
        "recall": 0.9843
      },
      "fitted_vs_true": [
        {
          "guide": 0,
          "ambient_true": 1.23,
          "ambient_fit": 1.21,
          "signal_true": 44.1,
          "signal_fit": 44.2,
          "pi_true": 0.1318,
          "pi_fit": 0.1318
        },
        {
          "guide": 1,
          "ambient_true": 2.93,
          "ambient_fit": 2.92,
          "signal_true": 18.8,
          "signal_fit": 18.9,
          "pi_true": 0.14,
          "pi_fit": 0.1398
        },
        {
          "guide": 2,
          "ambient_true": 1.09,
          "ambient_fit": 1.1,
          "signal_true": 42.9,
          "signal_fit": 43.5,
          "pi_true": 0.1442,
          "pi_fit": 0.1443
        },
        {
          "guide": 3,
          "ambient_true": 1.07,
          "ambient_fit": 1.06,
          "signal_true": 49.5,
          "signal_fit": 49.4,
          "pi_true": 0.147,
          "pi_fit": 0.147
        },
        {
          "guide": 4,
          "ambient_true": 2.47,
          "ambient_fit": 2.45,
          "signal_true": 37.2,
          "signal_fit": 37.4,
          "pi_true": 0.134,
          "pi_fit": 0.1341
        },
        {
          "guide": 5,
          "ambient_true": 2.84,
          "ambient_fit": 2.85,
          "signal_true": 47.0,
          "signal_fit": 47.0,
          "pi_true": 0.1442,
          "pi_fit": 0.1443
        },
        {
          "guide": 6,
          "ambient_true": 2.28,
          "ambient_fit": 2.24,
          "signal_true": 36.1,
          "signal_fit": 36.1,
          "pi_true": 0.1512,
          "pi_fit": 0.1513
        },
        {
          "guide": 7,
          "ambient_true": 2.75,
          "ambient_fit": 2.78,
          "signal_true": 19.6,
          "signal_fit": 19.9,
          "pi_true": 0.1388,
          "pi_fit": 0.1388
        }
      ],
      "cells_with_exactly_one_guide_called": 0.8645,
      "cells_with_exactly_one_guide_true": 0.8688
    }

## Reading the result
The mixture reaches precision 0.998 and recall 0.996 on 4000 cells with 8 guides, where 15% of cells carry two guides. Calling a guide whenever a cell has at least 1 UMI has recall 1.0 but precision 0.168, because ambient counts are common. A cut-off of 5 UMIs gives precision 0.589 and 10 UMIs gives 0.983 / 0.984, so a hand-picked cut-off only works when it happens to sit between the two rates of that guide. The fitted ambient rates, signal rates and carrier fractions in the table match the planted values closely, guide by guide.

## Use it in your own project
    from tool import assign_guides
    post, call, fits = assign_guides(C, size=depth)   # C: (cells, guides) UMI counts

`size` should be a positive per-cell factor with mean near 1, for example total expression UMIs divided by their median. `post[i, g]` is the probability that cell i carries guide g; `call` is `post > threshold`. Check `fits[g]['pi']` against the number of cells you expect per guide. For millions of cells use the same EM in a vectorised batch, or move to the guide-calling modules of Scanpy-based pipelines or Cell Ranger's CRISPR assignment.

## Limits
The Poisson model ignores overdispersion in real guide counts, so a heavy tail of high ambient cells can leak into the signal component; a negative binomial component is the usual fix. The model assumes one ambient rate per guide. Guides that no cell carries produce a degenerate fit, so inspect pi first. Cells with two true guides are handled only because each guide is fitted separately.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
