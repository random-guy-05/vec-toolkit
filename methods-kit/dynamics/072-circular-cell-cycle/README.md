# Methods Kit 072 — Continuous cell-cycle position on a circle

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

Two phase-associated activity scores can define a circular coordinate when their peaks are approximately a quarter cycle apart. This example reconstructs an angle and reports radial support.

**Background:** Circular latent coordinates for cell-cycle expression, Liang et al., Nature Communications 2020 (Cyclum). This implementation uses a direct trigonometric projection of paired programme scores. This example implements the core ideas in NumPy.

## Where it helps

Represent cycling cells continuously so neighbouring phases remain close across the start of a new cycle.

## How it works

Subtract reference centres and divide by reference scales for the two programme scores. Compute atan2 of the second coordinate and the first, wrapping the result into [0, 2π). Angular differences take the shorter way around the circle.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/072-circular-cell-cycle/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "estimated_phase_first_five": [
        3.976,
        5.637,
        5.018,
        1.398,
        1.84
      ],
      "median_absolute_error_radians": 0.101,
      "median_radius": 1.017,
      "distance_between_0.1_and_6.2": 0.183
    }

</details>

## Reading the result

The noisy paired measurements recover the simulated phase with small median error. A point just above zero and one just below 2π are close on the cycle.

## Use it in your own project

Use `infer_phase(g1s, g2m, centre, scales)` with two aligned cell vectors and length-two reference centres and scales. `angular_difference(a, b)` compares angles in radians. Use Cyclum to learn a circular latent direction.

## Limits

Reference centring and the relative programme phase set the angle’s interpretation. Near the origin phase becomes unstable, and a continuous phase estimate requires independent checks on cycling status.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
