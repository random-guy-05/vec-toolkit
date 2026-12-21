# Methods Kit 170 — Chemotaxis toward a gradient: a Keller–Segel toy

**Area:** Developmental models · **Kind:** teach · **Runtime:** < 1 s · **Dependencies:** NumPy

Simulate a cell density that diffuses and drifts up the gradient of a diffusible cue. A conservative face-flux update makes it possible to distinguish redistribution from a change in total cell number.

**Background** Keller & Segel, Journal of Theoretical Biology (1971), reduced to a periodic one-dimensional teaching model.

## Where it helps

Build a baseline for cell redistribution along a periodic one-dimensional axis. The same model structure also separates a predicted effect of directed motion from the effect of spreading in time-lapse density measurements.

## How it works

Cell flux is J = −Dₙ ∂ₓn + χn ∂ₓc. The cue obeys ∂ₜc = D꜀∂ₓₓc + pn − kc. Face velocities come from neighbour cue differences, with the upstream cell density multiplying velocity. A cell update subtracts outgoing flux and adds incoming flux, so total mass is conserved.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/170-keller-segel-chemotaxis/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "conditions": {
        "diffusion_only": {
          "cell_mass_change": 0.0,
          "density_sd": 0.00424,
          "density_cue_correlation": -0.0818
        },
        "chemotaxis": {
          "cell_mass_change": 0.0,
          "density_sd": 0.03288,
          "density_cue_correlation": 0.96681
        }
      }
    }

</details>

## Reading the result

Cell mass stays fixed in both runs. With a positive sensitivity, cell density becomes more variable and more strongly aligns with the original cue.

## Use it in your own project

Give evolve equal-length arrays of nonnegative densities and equally spaced signal measurements. Use one consistent unit system for dx, time and diffusion. Reduce the time step if an explicit stability check rejects the inputs. FiPy implements finite-volume terms for larger diffusion and advection models.

## Limits

The domain is periodic and regular. The model ignores crowding, stochastic individual motion, tissue growth and spatially variable sensing.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
