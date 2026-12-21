# Methods Kit 079 — Metastable macrostates from a cell-state Markov chain

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

This example uses slow modes of a reversible graph walk to identify two metastable sets. It measures how much stationary probability leaks out of either set in one step.

**Background:** Perron cluster analysis, Deuflhard & Weber, Linear Algebra and its Applications 2005. Cell-state transition aggregation, Lange et al., Nature Methods 2022 (CellRank). This example implements the core ideas in NumPy.

## Where it helps

Identify long-lived regions of a symmetric cell-state graph across which transitions are rare.

## How it works

Normalise a symmetric weight matrix by degrees to form a reversible walk. Diagonalise its symmetric conjugate and sort states by the second right eigenvector. Sweep cuts and minimise the cut flux divided by the smaller side’s stationary mass.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/079-metastable-markov-macrostates/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "leading_eigenvalues": [
        1.0,
        0.99644,
        0.10904,
        0.09792
      ],
      "mean_one_step_escape_max_group": 0.00186,
      "macrostate_sizes": [
        9,
        9
      ],
      "matches_blocks": true
    }

</details>

## Reading the result

The two planted blocks are recovered. The eigenvalue near one and low one-step escape indicate that a walk mixes within each block faster than it moves between them.

## Use it in your own project

Use `two_macrostates(weights)` for a symmetric nonnegative (states, states) matrix. `reversible_spectrum(weights)` exposes the slow eigenvectors and stationary probabilities. For directional dynamics and more groups, CellRank offers generalised Perron cluster analysis.

## Limits

The example assumes reversibility and a two-set partition. A disconnected graph can have multiple unit eigenvalues, and a weak gap after the second mode makes a two-group interpretation questionable.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
