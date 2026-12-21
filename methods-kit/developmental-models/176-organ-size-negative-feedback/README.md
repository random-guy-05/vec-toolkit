# Methods Kit 176 — Organ size control by negative feedback on proliferation

**Area:** Developmental models · **Kind:** teach · **Runtime:** < 1 s · **Dependencies:** NumPy

Model a tissue population whose proliferation rate falls as it grows. The same feedback law moves differently sized initial populations toward a predictable equilibrium.

**Background** A Hill-feedback growth law for a population, motivated by the organ-size control discussion in Conlon & Raff, Cell (1999).

## Where it helps

Fit a compact baseline to population-size trajectories from developing tissues or organoids. Recovery from different starting sizes provides evidence for steady regulation that a single final measurement cannot.

## How it works

Per-cell net growth is r/(1+(N/K)^h)−d. Setting it to zero gives N* = K(r/d−1)^(1/h) when r>d>0. The solver uses Runge–Kutta in log population so positive initial sizes remain positive.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/176-organ-size-negative-feedback/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "equilibrium": 707.11,
      "population_at_time_0_10_40": [
        [
          216.57,
          682.11,
          707.11
        ],
        [
          1377.87,
          729.84,
          707.11
        ]
      ]
    }

</details>

## Reading the result

One trajectory starts below the equilibrium and grows. The other begins above it and shrinks. Both are close to the same stationary size at the farthest time point.

## Use it in your own project

Feed positive starting values, a feedback size in the same units, and rates on the chosen time scale into growth_trajectory. Estimate uncertainty across independently tracked tissues. When available, compare size-based fits with direct proliferation and loss measurements. SciPy's solve_ivp can solve extensions with multiple interacting populations.

## Limits

A single global scalar controls growth. Space, delays, density versus volume, cell types and stochastic birth–death effects can all change the observed dynamics.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
