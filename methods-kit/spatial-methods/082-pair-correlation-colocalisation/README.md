# Methods Kit 082 — Pair correlation function for cell-type co-localisation

**Area:** spatial-methods · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

The pair correlation function g(r) is the density of cells at distance r from a typical cell, relative to random placement. Because it is the derivative of K rather than its running total, it tells you *at which distance* two cell types attract or avoid each other. This item gives an edge-corrected kernel estimator for auto (A with A) and cross (A with B) g, checked against closed forms.

**Background:** Pair correlation function and its kernel estimator, as described in Stoyan & Stoyan, *Fractals, Random Shapes and Point Fields* (Wiley 1994) and Illian, Penttinen, Stoyan & Stoyan, *Statistical Analysis and Modelling of Spatial Point Patterns* (Wiley 2008); Ripley's isotropic edge correction (Ripley 1977). A minimal NumPy implementation of the idea.

## Where it helps
Imaging-based spatial data where the question is about cell-type contacts: do progenitors sit within one or two cell diameters of a niche cell type, does a migrating population keep a fixed distance from a boundary type, does a signalling centre have a halo of responding cells. g reads directly in cell diameters, which K does not. In a model of tissue organisation, g for each pair of types is a compact summary to compare simulated and measured tissue.

## How it works
For centres A (n_A cells), partners B (n_B cells) and a window of area |W|,

    g_AB(r) = |W| / (n_A n_B) * sum_{i in A, j in B} w_ij k_h(r − d_ij) / (2 pi r)

- k_h is an Epanechnikov kernel of half-width h (integrates to one). Small h is noisy, large h blurs sharp features such as an exclusion zone.
- w_ij = 1 / (fraction of the circle of radius d_ij around cell i inside the window), the same exact rectangle correction as item 081.
- For auto g (A = B) the i = j pairs are dropped and n_A n_B becomes n (n − 1).
- g = 1 means no relationship, g > 1 attraction at that distance, g < 1 avoidance.

Closed forms used as checks: for a Thomas process (parents with intensity kappa, Gaussian offspring spread sigma), g_auto(r) = 1 + exp(−r^2 / 4 sigma^2) / (4 pi kappa sigma^2), and between parents and their own offspring g_cross(r) = 1 + exp(−r^2 / 2 sigma^2) / (2 pi kappa sigma^2).

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/082-pair-correlation-colocalisation/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "082-pair-correlation-colocalisation",
      "seed": 7,
      "window": [
        1.5,
        1.0
      ],
      "n_A": 43,
      "n_B": 445,
      "n_C": 527,
      "n_D": 400,
      "r": [
        0.02,
        0.04,
        0.06,
        0.09,
        0.14,
        0.2
      ],
      "bandwidth_h": 0.01,
      "g": {
        "A_parents_vs_B_offspring": {
          "estimated": [
            4.963,
            3.443,
            1.845,
            0.829,
            0.709,
            0.977
          ],
          "closed_form": [
            5.72,
            3.423,
            1.798,
            1.065,
            1.0,
            1.0
          ]
        },
        "B_vs_B_clustered": {
          "estimated": [
            3.184,
            2.79,
            2.035,
            1.164,
            0.741,
            0.907
          ],
          "closed_form": [
            3.637,
            2.89,
            2.084,
            1.311,
            1.013,
            1.0
          ]
        },
        "A_vs_C_avoiding": [
          0.0,
          0.533,
          0.908,
          1.065,
          0.985,
          0.976
        ],
        "A_vs_D_independent": [
          0.988,
          1.092,
          0.714,
          1.067,
          1.011,
          0.864
        ]
      },
      "bandwidth_sensitivity_g_AB_at_r0.04": {
        "h=0.005": 3.275,
        "h=0.01": 3.443,
        "h=0.02": 3.395
      },
      "closed_form_at_r0.04": 3.423
    }

## Reading the result
- **A (43 parent cells) with B (445 offspring):** at r = 0.04 the estimate is 3.443 against the closed form 3.423, and the attraction fades to about 1 by r = 0.2. With only 43 centres a single pattern is noisy: at r = 0.09 and 0.14 the estimate dips to 0.829 and 0.709 although the true value is about 1. At r = 0.02 the estimate (4.963) is below the closed form (5.72) because the kernel averages over a curve that is steep there.
- **B with B:** the offspring cluster with each other, 2.79 at r = 0.04 against 2.89.
- **A with C (C removed within 0.04 of any A):** g = 0 at r = 0.02, 0.533 at r = 0.04 (the kernel of half-width 0.01 straddles the exclusion edge) and about 1 from r = 0.06.
- **A with D (independent uniform):** values scatter around 1 (0.714 to 1.092); that spread is the noise level to expect with this many cells.
- **Bandwidth:** at r = 0.04, h = 0.005, 0.01 and 0.02 give 3.275, 3.443 and 3.395 against 3.423; here the curve is smooth enough that h barely matters, unlike near the exclusion edge.

## Use it in your own project
`pair_correlation(A, B, window, r, h, same=False)` takes `(n_A, 2)` and `(n_B, 2)` coordinates in `[0, W] x [0, H]`, `window = (W, H)`, distances `r` with `r >= h` and `max(r) + h <= min(W, H) / 2`. Pass the same array twice with `same=True` for auto g. Choose h around a third to a half of a cell diameter. Repeat over several tissue sections and average g, or build a null by relabelling types (or by the toroidal shift of item 083) to get envelopes. For large data use spatstat's `pcf` / `pcfcross` (R) or squidpy's `co_occurrence` as a binned alternative.

## Limits
Assumes stationarity within the window; a density gradient shows up as g ≠ 1. Rectangular windows only. No variance estimate is given; use replicate sections or simulation envelopes. The O(n_A n_B) distance matrix limits it to a few thousand cells per type.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
