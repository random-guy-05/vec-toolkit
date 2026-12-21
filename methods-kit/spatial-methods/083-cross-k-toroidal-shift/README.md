# Methods Kit 083 — Cross-type K function with a toroidal-shift null

**Area:** spatial-methods · **Kind:** build · **Runtime:** ~6 s · **Dependencies:** NumPy

Are cells of type A found near cells of type B more or less often than chance? The answer depends on the null. Shuffling type labels is the common choice, but when each type is clustered on its own it rejects independence far too often. This item computes the cross-type K function on a torus and tests it with the toroidal shift, which keeps each type's own pattern intact, and compares the two nulls on independent, attracting and avoiding types.

**Background:** Cross-type K function and the toroidal-shift test of independence, Lotwick & Silverman, J. Royal Statistical Society B 1982; see also Diggle, *Statistical Analysis of Spatial and Spatio-Temporal Point Patterns* (CRC 2013). A minimal NumPy implementation of the idea.

## Where it helps
Any spatial question of the form "does type B sit near type A": immune cells near a lesion, progenitors near a niche, two lineages that segregate during morphogenesis. In embryos most cell types are spatially clustered (they occupy tissues), so a label-shuffle test will call almost any pair "associated". The shift null tests the right thing: given where A is and given how B is arranged, is their relative position special?

## How it works
With periodic (wrap-around) distances on the window,

    K_AB(r) = |W| / (n_A n_B) * #{(i in A, j in B): d_ij <= r},   L_AB = sqrt(K_AB / pi)

Under independence of the two patterns E[K_AB(r)] = pi r^2. On a torus no edge correction is needed, because every circle of radius r <= min(W, H)/2 lies wholly in the (wrapped) window.

- **Toroidal-shift null:** translate all of B by a uniform random vector, modulo the window. B's internal structure (clusters, spacing) and A's are unchanged; only their relative position is randomised.
- **Label-shuffle null:** pool A and B, then reassign labels at random with the same counts. This makes the two types exchangeable, which also mixes their internal structures, so it tests "A and B are the same random labelling of one pattern", not "A and B are independent".
- **Global statistic:** T = max_r |L_AB(r) − mean null L_AB(r)|, p = (1 + #{T_null >= T_obs}) / (n_null + 1). The sign of the mean deviation says attraction (+) or avoidance (−).

The toroidal shift assumes the pattern is roughly stationary, so wrapping does not create seams; it is most natural for a rectangular crop well inside a tissue.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/083-cross-k-toroidal-shift/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "083-cross-k-toroidal-shift",
      "seed": 7,
      "window": [
        1.5,
        1.0
      ],
      "replicates_per_scenario": 14,
      "nominal_level": 0.05,
      "scenarios": {
        "independent_uniform": {
          "rejection_rate_shift_null": 0.0,
          "rejection_rate_label_shuffle_null": 0.14,
          "example_p_shift": 0.55,
          "example_mean_L_dev": -0.0009
        },
        "independent_clustered": {
          "rejection_rate_shift_null": 0.0,
          "rejection_rate_label_shuffle_null": 1.0,
          "example_p_shift": 0.85,
          "example_mean_L_dev": 0.0018
        },
        "attraction": {
          "rejection_rate_shift_null": 1.0,
          "rejection_rate_label_shuffle_null": 0.64,
          "example_p_shift": 0.01,
          "example_mean_L_dev": 0.0552
        },
        "avoidance": {
          "rejection_rate_shift_null": 1.0,
          "rejection_rate_label_shuffle_null": 1.0,
          "example_p_shift": 0.01,
          "example_mean_L_dev": -0.0258
        }
      }
    }

</details>

## Reading the result
Each scenario is repeated 14 times with 39 null draws per test, at nominal level 0.05.
- **Independent uniform types:** the shift null rejects 0 of 14, label shuffle 0.14 (2 of 14); both are about right for this sample size.
- **Independent clustered types:** the shift null rejects 0 of 14, the label-shuffle null rejects all 14 (1.0). The types are unrelated, but each is clustered, and pooling and relabelling spreads the clusters of one type onto the other, so the null curve sits above the observed one.
- **Attraction (B scattered around A):** the shift null detects it every time (1.0), label shuffle only 0.64, because its null is widened by the clustering it mixes in. The example has mean L deviation +0.0552 and p = 0.01.
- **Avoidance (B kept 0.07 away from A):** both nulls reject every time; the example deviation is −0.0258.

## Use it in your own project
- `cross_k_torus(A, B, window, r)`: `(n_A, 2)` and `(n_B, 2)` coordinates in `[0, W) x [0, H)`, `r <= min(W, H)/2`.
- `cross_k_test(A, B, window, r, n_null, rng, null="shift"|"labels")` returns `p`, `mean_dev`, `obs` and `null_mean`.
- `shifted(B, window, rng)` and `torus_dist(A, B, window)` are reusable for other cross-type statistics (for example the cross pair correlation of item 082).

On real tissue, cut a rectangular region inside the tissue, translate coordinates to start at zero and use its size as `window`. If the tissue is not stationary at the window scale, use a restricted shift (small translations only) or a model-based null. For large data spatstat's `Kcross` with `rshift` (R) implements the same test.

## Limits
Assumes stationarity, so the wrap-around does not join unlike regions. Pairwise distances are O(n_A n_B). The torus is a convenience: it is exact for the shift test but changes K slightly compared with a planar estimate. The test is for independence of two given patterns, not a model of why they attract.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
