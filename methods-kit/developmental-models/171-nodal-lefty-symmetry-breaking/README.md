# Methods Kit 171 — Nodal–Lefty reaction–diffusion and left–right symmetry breaking

**Area:** Developmental models · **Kind:** teach · **Runtime:** < 1 s · **Dependencies:** NumPy

Test whether a transient lateral cue leaves an asymmetric response in a self-activating, self-inhibiting developmental circuit. The reflecting model also shows what happens with mirrored and symmetric inputs.

**Background** Nakamura et al., Developmental Cell (2006), demonstrated how self-enhancement and lateral inhibition can produce asymmetric Nodal activity. This is a phenomenological two-field model.

## Where it helps

Use this toy as a starting point for interpreting left and right profiles in developmental time series. Compare plausible effects of feedback and cue location before adding geometry or additional regulatory species.

## How it works

An activator induces itself through a saturating quadratic response and induces a diffusible inhibitor. The inhibitor suppresses activator proportionally to their product and diffuses faster on the grid. A cue enters the activator equation temporarily, then the two fields evolve on their own.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/171-nodal-lefty-symmetry-breaking/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "cue": "first sixth of the trajectory",
      "conditions": {
        "left": {
          "activator_asymmetry": 0.9999,
          "mean_activator": 0.4432,
          "mean_inhibitor": 0.2105
        },
        "none": {
          "activator_asymmetry": 0.0,
          "mean_activator": 0.0,
          "mean_inhibitor": 0.0
        },
        "right": {
          "activator_asymmetry": -0.9999,
          "mean_activator": 0.4432,
          "mean_inhibitor": 0.2105
        }
      }
    }

</details>

## Reading the result

Biasing opposite sides reverses the signed asymmetry. The spatially symmetric run has near-zero asymmetry, which keeps the interpretation of the response tied to the transient bias.

## Use it in your own project

Pass equal-length arrays of initial activator, inhibitor, and cue into evolve. The asymmetry function excludes a central sample on odd grids. Align specimens to a shared left–right axis before computing asymmetry and compare each side against independently measured background. FiPy handles larger domains and additional boundary conditions.

## Limits

The equation is a simplified response model. It uses one dimension, a prescribed cue, no moving boundary and phenomenological parameters that require independent estimation for quantitative predictions.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
