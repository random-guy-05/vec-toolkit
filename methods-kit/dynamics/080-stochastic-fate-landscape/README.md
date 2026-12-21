# Methods Kit 080 — Waddington-style landscape from stochastic activities

**Area:** Trajectories, velocity and fate · **Kind:** teach · **Runtime:** <10 s · **Dependencies:** NumPy

This example estimates a two-dimensional developmental landscape from the occupancy of a noisy two-activity model. Its known double well makes the inferred barrier directly testable.

**Background:** Waddington’s developmental landscape, The Strategy of the Genes, 1957. Potential landscapes of regulatory dynamics, Ferrell, Current Biology 2012. This example implements the core ideas in NumPy.

## Where it helps

Interpret density patterns as an illustrative landscape for two measured programme activities, with assumptions that make the interpretation testable.

## How it works

In difference and total coordinates d and s, use potential (d² - 1)²/4 + s²/2. Simulate overdamped gradient dynamics with Gaussian increments of variance 2D dt. At equilibrium density is proportional to exp(-U/D). Bin the samples and estimate U up to a constant from -D log density.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/080-stochastic-fate-landscape/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "walkers": 12000,
      "fraction_a_above_b": 0.498,
      "known_barrier": 0.25,
      "estimated_barrier": 0.274
    }

</details>

## Reading the result

The symmetric wells attract roughly equal numbers of walkers. The histogram barrier is close to the known value, with differences from finite sampling, bin size, and time discretisation.

## Use it in your own project

Use `simulate(n_walkers, n_steps, diffusion, dt, rng)` for synthetic 2D points and `occupancy_landscape(points, bins, diffusion, prior=0.5)` for a density-derived grid. SciPy or scikit-learn kernel density tools offer smooth density estimates.

## Limits

Density alone cannot quantify transition direction or barrier heights in an arbitrary cell population. Non-equilibrium flux, sampling biases, and unknown noise scale change the interpretation.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
