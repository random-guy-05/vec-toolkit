# Methods Kit 065 — RNA velocity: fitting the dynamical model for one gene

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** ~7 s · **Dependencies:** NumPy

The steady-state model needs genes to reach equilibrium. The dynamical model does not: it fits the whole trajectory a gene takes through the (unspliced, spliced) plane, an induction arc followed by a repression arc, and gives each cell a position on it. This item implements that fit for one gene and compares its degradation estimate with the steady-state line on a gene that is switched off before it settles.

**Background:** RNA velocity, dynamical model; Bergen, Lange, Peidli, Wolf & Theis, Nature Biotechnology 2020 (scVelo). A minimal NumPy implementation of the idea (profile fit over latent time with `beta` fixed to 1), not the published software or its EM algorithm.

## Where it helps
- Genes with transient expression, which dominate fast developmental programmes and are exactly the ones the steady-state model gets wrong.
- Getting a latent time per cell that is gene-specific and has a physical unit (inverse degradation rate), useful to compare against pseudotime from item 061.
- Understanding what a velocity tool is optimising, before reading a large code base.

## How it works
With `beta = 1` fixing the time unit, the model has rates `alpha` (transcription during induction) and `gamma` (degradation), and phase lengths `t_on` and `t_off`. The curve is `u(t) = alpha/beta + (u0 - alpha/beta) e^{-beta t}`, with `s(t)` given in closed form, followed from `(0, 0)` for `t_on`, then with `alpha = 0`. For given parameters every cell is assigned its nearest point on the curve (its latent time) and the loss is the summed squared distance. A coordinate pattern search on the log-parameters minimises it from several starting points.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/065-rna-velocity-dynamical-model/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "065-rna-velocity-dynamical-model",
      "seed": 7,
      "n_cells": 300,
      "true": {
        "alpha": 5.0,
        "gamma": 0.5,
        "t_on": 4.0,
        "t_off": 6.0
      },
      "dynamical_fit": {
        "alpha": 5.0075,
        "gamma": 0.487,
        "t_on": 3.8498,
        "t_off": 7.9597
      },
      "relative_error_gamma_dynamical": 0.0259,
      "relative_error_gamma_steady_state_line": 1.9814,
      "spearman_latent_time_vs_true_time": 0.9775,
      "fit_sse_over_noise_floor": 0.302
    }

</details>

## Reading the result
On 300 cells from `alpha=5, gamma=0.5, t_on=4, t_off=6`, the fit returns alpha 5.0075 and gamma 0.487 (relative error 0.0259). The steady-state line on the same cells has relative error 1.9814, because the gene never reaches its plateau. The latent time ranks cells with Spearman 0.9775 against the true time. `t_off` comes out at 7.9597 instead of 6: once the gene has decayed to near zero, extra repression time adds almost no curve length, so `t_off` is poorly determined. The fit error sits at 0.302 of the 2-D noise level, below 1 because projecting onto the curve removes the noise component along it.

## Use it in your own project
    from tool import fit_dynamical
    fit = fit_dynamical(u, s)   # u, s: (n_cells,) on the same scale
    fit['gamma'], fit['alpha'], fit['latent_time']

Both counts must be on one scale because `beta` is fixed to 1; real tools fit a scale factor between `u` and `s` as well. Use kNN-smoothed counts. For genome-wide fits with a shared latent time and the full EM, use scVelo's `recover_dynamics`.

## Limits
One gene at a time, no shared time across genes. Fixed `beta`. Gaussian-type loss, whereas counts are overdispersed. Phases that the data barely cover (here `t_off`) are not identifiable. A pattern search can end in a local minimum, so several starting points are used.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
