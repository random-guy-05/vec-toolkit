# Methods Kit 064 — RNA velocity: the steady-state model from spliced and unspliced counts

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Unspliced pre-mRNA turns into spliced mRNA, which then decays. If a gene is at equilibrium the ratio of unspliced to spliced is fixed by the rates; cells off that ratio are moving. This item simulates a gene with exact kinetics, fits the equilibrium line from cells at the extremes of the phase portrait, and returns the signed velocity `u - gamma_hat s` for every cell.

**Background:** RNA velocity, steady-state model; La Manno et al., Nature 2018. A minimal NumPy implementation of the idea (extreme-quantile line fit with optional offset), not the published software.

## Where it helps
- scRNA-seq time courses with spliced and unspliced counts, where you want a direction of change for each cell rather than just an ordering.
- Deciding which genes are usable for velocity: genes whose cells never plateau give a biased line (shown below).
- As the first, cheap velocity model before the dynamical one (item 065).

## How it works
The gene obeys `du/dt = alpha - beta u` and `ds/dt = beta u - gamma s`. At equilibrium `u = (gamma/beta) s`. The fit uses cells where `s` or `u` is in its top quantile (default 5%) or both are in their bottom quantile, and regresses `u` on `s` with an offset. The estimated slope is `gamma_hat = gamma/beta`, and the velocity is `v = u - (gamma_hat s + offset)`, which has the sign of `ds/dt` up to the positive factor `beta`. The closed-form solution of the two equations is used for simulation and is tested against small-step Euler integration.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/064-rna-velocity-steady-state/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "064-rna-velocity-steady-state",
      "seed": 7,
      "n_genes_per_kind": 40,
      "reaches_equilibrium": {
        "median_gamma_hat_over_true_gamma_over_beta": 0.9778,
        "median_abs_relative_error": 0.0285,
        "mean_sign_agreement_of_velocity_with_true_ds_dt": 0.9295
      },
      "short_pulse": {
        "median_gamma_hat_over_true_gamma_over_beta": 0.0818,
        "median_abs_relative_error": 0.9182,
        "mean_sign_agreement_of_velocity_with_true_ds_dt": 0.8476
      }
    }

## Reading the result
With 40 genes of each kind and 800 cells per gene, genes that reach equilibrium give a median `gamma_hat / (gamma/beta)` of 0.9778 (median relative error 0.0285), and the sign of the velocity agrees with the true `ds/dt` for 0.9295 of cells with a clear change. Genes that are switched on only briefly never reach a plateau: the median ratio is 0.0818 (median relative error 0.9182), the fitted line is almost flat, and sign agreement drops to 0.8476.

## Use it in your own project
    from tool import fit_steady_state, velocity
    g, off, used = fit_steady_state(u, s, quantile=0.05)  # u, s: (n_cells,) normalised counts of one gene
    v = velocity(u, s, g, off)

Normalise `u` and `s` the same way (library-size and the same smoothing, ideally kNN averaging) before fitting. Fit gene by gene, then keep genes with a good fit and enough cells in both extremes. For real data use scVelo or velocyto; this item is the model explained in about 30 lines.

## Limits
It assumes a shared splicing rate `beta` of 1 in time units, so `gamma_hat` is a ratio. It needs genes that reach both equilibria; transient genes give wrong lines, as the table shows. It assumes constant kinetics per gene across all cells, so a lineage-specific rate change looks like noise.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
