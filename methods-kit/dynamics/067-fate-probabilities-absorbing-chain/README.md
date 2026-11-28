# Methods Kit 067 — Fate probabilities from an absorbing Markov chain

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Once you have a cell-to-cell transition matrix (from pseudotime, velocity or real time) and know which cells are mature, each progenitor's chance of ending in each fate has an exact answer: make the mature cells absorbing and solve one linear system. This item builds a forward-biased kNN random walk on a branching point cloud, computes fate probabilities and expected steps to absorption, and checks the solver against the gambler's-ruin closed form and a Monte Carlo walk.

**Background:** Absorption probabilities of finite Markov chains (fundamental matrix; Kemeny & Snell, *Finite Markov Chains*, 1960). Used for cell fate in Palantir (Setty et al., Nature Biotechnology 2019) and CellRank (Lange et al., Nature Methods 2022). This is a minimal NumPy implementation of the idea, not either published package.

## Where it helps
- Branching scRNA time courses (germ-layer or lineage splits) where you want a soft, per-cell fate bias rather than a hard branch label.
- Velocity- or pseudotime-directed graphs: any row-stochastic matrix works, so you can swap in your own kernel.
- Spotting when commitment happens: plot the probability of each fate along pseudotime and find where it leaves 0.5.
- Comparing fate maps between conditions (for example a knockout and a control) on the same footing.

## How it works
Split cells into transient `T` and absorbing `A` (one group per fate). With `Q = P[T, T]` and `R_f = sum over cells j in fate f of P[T, j]`:

    B = (I - Q)^-1 R          # B[i, f] = P(walk from i is absorbed in fate f)
    N = (I - Q)^-1 1          # expected steps to absorption

`B` follows from first-step analysis, `B = Q B + R`. Rows of `B` sum to 1 when every transient cell can reach some absorbing cell. The transition matrix here is a kNN Gaussian kernel tilted forward along a known ordering `tau`:

    P_ij ∝ exp(-d_ij^2 / 2s^2) · exp(bias (tau_j - tau_i) / s)

Choices that matter: which cells you call terminal, the neighbour count `k`, and the forward `bias`. A strong bias makes walks run straight to the junction, so the split is decided by the few cells right at the branch point and fate probabilities become noisy from sample to sample; a weaker bias or larger `k` averages over more cells.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/067-fate-probabilities-absorbing-chain/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "067-fate-probabilities-absorbing-chain",
      "seed": 7,
      "n_cells": 900,
      "n_terminal_cells_per_fate": [
        27,
        28
      ],
      "row_sums_of_B_min_max": [
        1.0,
        1.0
      ],
      "stem_start_fate_probabilities_mean": [
        0.2264,
        0.7736
      ],
      "mean_probability_of_arm0_fate_along_arm0": {
        "arm0_tau_1.0-1.3": 0.8965,
        "arm0_tau_1.3-1.6": 1.0,
        "arm0_tau_1.6-1.9": 1.0
      },
      "stem_start_arm0_probability_over_8_resampled_clouds": {
        "mean": 0.536,
        "sd": 0.1028
      },
      "mean_steps_to_absorption_stem_start": 69.1,
      "monte_carlo_vs_linear_algebra_max_abs_diff": 0.0156,
      "gamblers_ruin_check_from_state_4": {
        "linear_algebra": 0.81663076,
        "closed_form": 0.81663076
      }
    }

## Reading the result
The Y-shaped cloud has 900 cells: a stem and two symmetric arms, with the last 27 and 28 cells of each arm made absorbing. Rows of `B` sum to 1.0. Cells at the start of the stem have fate probabilities 0.2264 and 0.7736: this one sample leans towards the second arm because of how cells happen to fall at the junction. Across 8 freshly sampled clouds the same quantity averages 0.536 with sd 0.1028, which is what a symmetric branch should give, plus sampling noise at the branch point. Along the first arm the probability of that arm's fate is already 0.8965 just past the junction (tau 1.0–1.3) and 1.0 further out, so commitment happens right after the split. Walks from the stem start take 69.1 steps on average to be absorbed. The linear-algebra answer agrees with 3000-walk Monte Carlo to within 0.0156 (the Monte Carlo error itself), and the gambler's-ruin check matches the closed form `(1 - q^4)/(1 - q^10)` to 8 decimals (0.81663076).

## Use it in your own project
    from tool import forward_transitions, dense_matrix, absorption
    nn, p = forward_transitions(X, tau, k=30, bias=2.0)  # X: (n_cells, n_pcs); tau: (n_cells,) pseudotime
    P = dense_matrix(nn, p)                              # or any row-stochastic (n, n) matrix of your own
    B, N = absorption(P, [idx_fate_a, idx_fate_b])       # B: (n, n_fates), N: (n,)

Choose terminal cells from markers or clusters of mature types, not from the walk itself. `absorption` uses a dense solve, fine to a few thousand cells; for larger data use a sparse matrix and an iterative solver (GMRES), as CellRank does, or move to CellRank itself, which also estimates terminal states.

## Limits
Results depend on the transition matrix: a wrong direction (bad pseudotime or velocity) gives confident wrong fates. Every transient cell must reach an absorbing cell, or `I - Q` is singular. Fate probabilities say where a walk on this graph ends, which is a model of fate, not a lineage measurement (see item 070 for clonal data).

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
