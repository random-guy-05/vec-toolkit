# Methods Kit 033 — Non-negative matrix factorisation for gene programmes, with k chosen by stability

**Area:** representation · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

NMF factorises a non-negative cells x genes count matrix into gene programmes (non-negative gene weightings) and per-cell programme usages, so that a cell is an additive mix of programmes. Unlike PCA components, programmes have no negative weights and often read as a cell type or an activity such as proliferation. This item implements Poisson NMF with multiplicative updates from scratch, shows that it recovers planted programmes, and chooses the number of programmes k by how reproducibly they come back from different random starts.

**Background:** NMF with multiplicative updates; Lee & Seung, Nature 1999 and NeurIPS 2001. Choosing k by consensus over restarts: Brunet et al., PNAS 2004; dispersion coefficient: Kim & Park, Bioinformatics 2007; clustering programmes across restarts for stability: Kotliar et al., eLife 2019 (cNMF). A minimal NumPy implementation of these ideas, not the published software.

## Where it helps
- Finding co-expressed gene programmes in scRNA-seq or imaging panels: cell identity programmes plus activity programmes (cell cycle, stress, signalling responses) that cut across cell types.
- Time courses and embryos, where a cell is often a mixture of an outgoing and an incoming state; usages show the mix directly.
- Perturbation data: compare programme usages between control and perturbed cells instead of thousands of single genes.
- In your own project the stability check is the part to keep: it gives a reason for the number of programmes you report.

## How it works
- Model: X ~ W H with W (cells x k) >= 0 and H (k x genes) >= 0. The objective is the generalised KL divergence D(X || WH) = sum X log(X / WH) - X + WH, which is the Poisson log-likelihood up to constants, a natural choice for counts.
- Updates (Lee & Seung 2001): H <- H * (W^T (X / WH)) / (W^T 1), then W <- W * ((X / WH) H^T) / (1 H^T). Each update multiplies by a non-negative factor, so non-negativity is kept, and each is a majorise-minimise step, so D never increases.
- Scale: W H is unchanged if a column of W is multiplied and the matching row of H divided by the same number. The code rescales each programme to sum to 1 over genes, so it reads as a distribution over genes.
- Choosing k: NMF is non-convex and its fit always improves with k, so the objective cannot choose k. Instead fit 8 random starts per k. For each pair of runs, match programmes one-to-one (brute force over permutations) by cosine similarity and take the worst matched pair; report the median over pairs. When k is right, every programme comes back. When k is too small, runs merge different pairs of programmes; when k is too large, they split a programme in different ways. The consensus dispersion (Brunet et al. consensus matrix of dominant-programme assignments, summarised as mean 4 (C - 1/2)^2) is reported alongside.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/033-nmf-programmes-stability/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "033-nmf-programmes-stability",
      "seed": 7,
      "data": "200 cells x 60 genes, Poisson counts from 4 planted programmes of 15 genes each",
      "kl_objective": {
        "iteration_1": 62058.6,
        "iteration_10": 6005.1,
        "iteration_100": 5814.9,
        "iteration_300": 5812.0,
        "largest_increase_between_iterations": 0.0
      },
      "k4_recovery": {
        "matched_cosine_to_planted_programmes": [
          1.0,
          1.0,
          0.999,
          1.0
        ],
        "cells_whose_dominant_programme_is_recovered": 0.975
      },
      "choosing_k_8_restarts": {
        "k_2": {
          "median_worst_matched_cosine": 0.707,
          "consensus_dispersion": 0.357,
          "mean_kl_over_restarts": 39702.0
        },
        "k_3": {
          "median_worst_matched_cosine": 0.715,
          "consensus_dispersion": 0.585,
          "mean_kl_over_restarts": 21755.3
        },
        "k_4": {
          "median_worst_matched_cosine": 1.0,
          "consensus_dispersion": 1.0,
          "mean_kl_over_restarts": 5815.6
        },
        "k_5": {
          "median_worst_matched_cosine": 0.224,
          "consensus_dispersion": 0.927,
          "mean_kl_over_restarts": 5658.1
        },
        "k_6": {
          "median_worst_matched_cosine": 0.236,
          "consensus_dispersion": 0.929,
          "mean_kl_over_restarts": 5541.8
        }
      },
      "k_with_highest_stability": 4
    }

## Reading the result
The KL objective falls from 62058.6 after the first update to 5812.0 after 300, and it never rises between iterations (largest increase 0.0), as the Lee-Seung argument guarantees. At k = 4 all four fitted programmes match the planted ones with cosine 0.999 to 1.0, and 0.975 of cells get the same dominant programme as their planted usage (the rest are cells whose usage is close to an even mix).

The stability scan picks k = 4. There the worst matched programme between any two restarts has cosine 1.0 and the consensus dispersion is 1.0. At k = 2 and 3 the worst match drops to 0.707 and 0.715, because different restarts merge different programmes. At k = 5 and 6 it drops to 0.224 and 0.236: the extra programme is a different split each time. Meanwhile the mean KL keeps falling (5815.6, 5658.1, 5541.8 for k = 4, 5, 6), so fit quality alone would always ask for more programmes. The consensus dispersion is less sharp on the high side (0.927 and 0.929 at k = 5 and 6), because a small extra programme rarely changes which programme dominates a cell; matching the programmes themselves sees the split directly.

## Use it in your own project
- `nmf_kl(X, k, n_iter=300, seed=0)` takes a non-negative (cells, genes) array of counts and returns `W (cells, k)`, `H (k, genes)` with rows of H summing to 1. Use highly variable genes (a few hundred to two thousand) and raw counts; do not centre or log-standardise, since NMF needs non-negative input.
- `programme_stability(X, k, n_restarts, n_iter, seed)` returns the median worst matched cosine and the fits; scan k and pick the largest k before stability drops. `best_match` brute-forces permutations, so above k = 8 replace it with the Hungarian algorithm or cluster all programmes from all runs as cNMF does.
- Top genes of a programme: `np.argsort(H[j])[::-1][:20]`. Per-cell usage fractions: `W / W.sum(1, keepdims=True)`.
- For large data move to scikit-learn's `NMF` (with `beta_loss="kullback-leibler"`, solver `"mu"`) or the cNMF package, which wraps the restart-and-cluster procedure.

## Limits
Multiplicative updates converge slowly near the optimum and can stall at zeros; coordinate-descent or HALS solvers are faster. Brute-force matching limits k to about 8. Stability says that a factorisation is reproducible, not that it is biologically right: a strong technical factor (depth, batch) is also reproducible. Library size is absorbed into W; normalise or add a depth programme if you need usages comparable across cells.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
