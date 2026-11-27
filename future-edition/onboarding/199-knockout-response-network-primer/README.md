# Toolkit 199 — Why two knockouts share (or don't share) responses: a toy linear network

**Area:** onboarding · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

A perturbation task can ask you to predict the effect of one knockout from data on another. Whether that can work depends on how much the two genes' downstream networks overlap. This item uses a toy linear gene-regulatory network to show the exact facts behind that intuition: genes not downstream of the knocked-out gene do not move, and the similarity of two knockout responses grows with their regulatory overlap.

## Why it matters for the next edition
"Transfer the response of knockout A to knockout B" is a natural first baseline for perturbation tasks. The toy shows when it is reasonable (strongly shared targets) and how badly it fails otherwise (targets unique to each gene). It also gives a clean check for any network-based model: genes outside the knocked-out gene's descendants should not change.

## What the tool does
Steady state of a linear network with `W[i, j]` = effect of gene j on gene i and basal production `b`:

    x = W x + b   ->   x* = (I - W)^-1 b

(The network is scaled so that the fixed-point iteration converges; the tool checks the solve against iteration.) A knockout of gene k removes its production (row k of W and `b_k` set to zero), and the response is `delta = x*_KO − x*_control`.

The network has two regulators, A and B. A regulates 10 shared genes and 10 A-only genes; B regulates 10 B-only genes and the shared genes with relative strength `s` (same sign as A). Modules have short feed-forward chains, and a background block feeds into the shared module. Responses are compared by cosine similarity (excluding the two knocked-out genes) and by the relative error of using A's response as the prediction for B's.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/199-knockout-response-network-primer/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "solve_vs_iteration_max_diff_below_1e-8": true,
      "knocked_out_gene_change_equals_minus_control": true,
      "genes_not_downstream_of_A": 39,
      "max_abs_change_outside_A_descendants": 0.0,
      "shared_strength_sweep": {
        "0.0": {
          "cosine_A_vs_B": 0.0,
          "naive_transfer_rel_error": 2.123,
          "genes_moved_A": 21,
          "genes_moved_B": 11
        },
        "0.5": {
          "cosine_A_vs_B": 0.3889,
          "naive_transfer_rel_error": 1.525,
          "genes_moved_A": 21,
          "genes_moved_B": 21
        },
        "1.0": {
          "cosine_A_vs_B": 0.5801,
          "naive_transfer_rel_error": 1.0214,
          "genes_moved_A": 21,
          "genes_moved_B": 21
        },
        "2.0": {
          "cosine_A_vs_B": 0.6963,
          "naive_transfer_rel_error": 0.7181,
          "genes_moved_A": 21,
          "genes_moved_B": 21
        }
      }
    }

## Reading the result
- The linear solve and the iteration agree, and the knocked-out gene changes by exactly minus its control level.
- 39 of 60 genes are not downstream of A, and their maximum change is 0.0, exactly.
- With no shared regulation (`s` = 0), the responses are orthogonal (cosine 0.0), and copying A's response to predict B gives relative error 2.123, worse than predicting no change (error 1).
- Cosine similarity rises with overlap: 0.3889 at `s` = 0.5, 0.5801 at 1.0, 0.6963 at 2.0. Even at `s` = 2.0, the naive transfer still has relative error 0.7181, because A-only genes move in A and not in B.
- A moves 21 genes; B moves 11 without overlap and 21 with it.

## Use it on your own predictions
    from tool import knockout, descendants, cosine
    delta_k = knockout(W, b, k)         # any W with spectral radius < 1, b: basal production
    moved = descendants(W, k)           # genes that can change at all
If you have a prior network (even a rough one), compare the downstream sets of the two genes before trusting a response transfer. On data, the cosine between two measured knockout responses gives the same diagnostic.

## Limits
- Real gene regulation is non-linear, saturating, cell-type specific and noisy; responses also include composition changes.
- A knockout here removes production instantly and completely; see item 188 for mosaic deletion and perdurance.
- Network structure and weights are invented.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
