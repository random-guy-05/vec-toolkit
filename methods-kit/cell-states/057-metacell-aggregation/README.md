# Methods Kit 057 — Metacells and the bias–variance trade-off

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

Metacells average comparable cell profiles to reduce sampling noise. This example separates noise variance from the signal distortion introduced when pooling across a state boundary.

**Background:** Metacells, Baran et al., Genome Biology 2019. This example implements the core ideas in NumPy.

## Where it helps

Average neighbouring cells before examining combinations of noisy features, while retaining the resolution needed for boundaries and rare states.

## How it works

Sort cells by a supplied coordinate, form consecutive groups, and average within each. In the simulation the known means of each cell let you compare the average’s noise with the error caused by pooling dissimilar cells.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/057-metacell-aggregation/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "by_group_size": {
        "1": {
          "groups": 240,
          "noise_mse": 0.3852,
          "within_group_signal_mse": 0.0
        },
        "5": {
          "groups": 48,
          "noise_mse": 0.0846,
          "within_group_signal_mse": 0.0005
        },
        "20": {
          "groups": 12,
          "noise_mse": 0.0234,
          "within_group_signal_mse": 0.013
        },
        "60": {
          "groups": 4,
          "noise_mse": 0.0141,
          "within_group_signal_mse": 0.0593
        }
      }
    }

</details>

## Reading the result

Larger groups reduce noise on average. Very large groups blur the sharp expression change and the smooth trend within groups.

## Use it in your own project

Use `aggregate(expression, labels)` with a cells-by-features matrix and precomputed group ids, optionally from `local_groups(coordinate, size)` on a one-dimensional trajectory. MetaCell and SuperCell construct groups on real graphs.

## Limits

Grouping on a single coordinate is a teaching example. On real data, check that aggregated cells come from comparable states and account for specimen structure.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
