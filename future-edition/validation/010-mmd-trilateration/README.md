# Toolkit 010 — Estimating a new file's MMD to the hidden truth from anchors

**Area:** Local validation and score prediction · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

MMD is a squared distance between kernel mean embeddings. If a few anchors have known MMD to the hidden truth, the geometry fixes much of what a new file's MMD must be, because you can compute every distance between the new file and the anchors locally. This item turns that into an estimate and a rigorous bound.

## Why it matters for the next edition
Distribution-distance metrics (the MMD-style ones in the 3D MERFISH and scRNA tasks) respond to composition and geometry in ways that a gene-level proxy does not capture. A participant with several scored anchors can predict a new file's MMD far better than by guessing from its nearest anchor, and can tell when the prediction is only loosely constrained.

## What the tool does
With `mmd2(P, T) = ||mu_P - mu_T||^2` and anchors `A_k` with known `r_k = MMD^2(A_k, T)`:

1. Write the candidate embedding as `p = sum_k w_k mu_k` (affine, `sum w = 1`) plus an orthogonal remainder `q`; solve for `w` from the local Gram matrix.
2. Then exactly `||p - mu_T||^2 = sum_k w_k r_k - 1/2 w' D w`, where `D` is the anchor-anchor MMD^2 matrix.
3. `MMD^2(C, T) = ||q||^2 + ||p - mu_T||^2 + 2 <q, p - mu_T>`, and the last term is bounded by `2 ||q|| ||p - mu_T||`. This gives `estimate`, `lower` and `upper` in `trilaterate`.

Kernel: Gaussian with bandwidth 1.5 on 5-dimensional synthetic cells (illustrative reimplementation; check veckit for the official MMD definition, kernel and bandwidth). The estimate is exact when the candidate lies in the anchors' affine span.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/010-mmd-trilateration/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "bandwidth": 1.5,
      "anchors_real_mmd2": [
        0.03858,
        0.0773,
        0.18568,
        0.03783,
        0.10271,
        0.17983
      ],
      "candidates": {
        "mixture_of_anchors_0_1": {
          "hidden_true_mmd2": 0.03456,
          "trilateration": 0.03456,
          "bound": [
            0.03456,
            0.03456
          ],
          "remainder_sq": 0.0,
          "nearest_anchor_guess": 0.03858
        },
        "new_file_near_truth": {
          "hidden_true_mmd2": 0.0121,
          "trilateration": 0.0387,
          "bound": [
            0.00095,
            0.07645
          ],
          "remainder_sq": 0.0236,
          "nearest_anchor_guess": 0.03858
        },
        "new_file_far": {
          "hidden_true_mmd2": 0.26755,
          "trilateration": 0.25974,
          "bound": [
            0.08709,
            0.43238
          ],
          "remainder_sq": 0.03284,
          "nearest_anchor_guess": 0.18568
        }
      }
    }

## Reading the result
- `mixture_of_anchors_0_1` is the two anchors pooled. It is in the span, so the remainder is 0, the estimate equals the hidden value (0.03456) and the bound has zero width. The nearest-anchor guess is 0.03858.
- `new_file_near_truth` is not in the span (remainder 0.0236). The estimate is 0.0387 against a true 0.0121, so it is 3 times too high, but the bound [0.00095, 0.07645] contains the true value. The nearest-anchor guess (0.0386) is no better here.
- `new_file_far` has remainder 0.0328, estimate 0.2597 against a true 0.2676, bound [0.0871, 0.4324]. The nearest-anchor guess, 0.1857, is off by 0.08, which is further than the trilateration estimate.
- The bound is wide whenever the remainder is large. The estimate is exact only for files that are combinations of anchors, for example mixtures of files that were scored.

## Use it on your own predictions
    from tool import mmd2, inner_products, trilaterate
    G = inner_products([candidate_cells] + anchor_cells_list, bandwidth)   # arrays: cells x features
    out = trilaterate(G, r_known)       # r_known: anchors' MMD^2 to truth, same kernel
    out["estimate"], out["lower"], out["upper"], out["weights"], out["remainder_sq"]
This is only valid if the board's MMD uses the same kernel, bandwidth, feature space and normalisation as your local one. Check that with the veckit definition before using real board values for `r_known`; if they differ, the estimate is wrong, not just noisy.

## Limits
- Needs the exact kernel and features of the real metric. A different kernel makes the identities invalid.
- Board MMD may be computed on subsamples or a different cell count; the identities here use full V-statistics on the given sets.
- `remainder_sq` can be large for genuinely new files; the bound then loses most of its value.
- With many anchors and few cells, the Gram matrix can be ill-conditioned (a small ridge, 1e-10, is added).
- Cost is quadratic in cells for each Gram entry.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
