# Methods Kit 074 — Aligning two trajectories with dynamic time warping

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

Dynamic time warping aligns comparable trajectories sampled with different timing. This example exposes the monotone path so you can inspect how much each series was stretched.

**Background:** Dynamic time warping, Sakoe & Chiba, IEEE Transactions on Acoustics, Speech, and Signal Processing 1978. Single-cell trajectory alignment, Alpert et al., Cell Systems 2018. This example implements the core ideas in NumPy.

## Where it helps

Compare ordered developmental profiles across blocks with uneven sampling rates or transient delays.

## How it works

Add the squared feature distance at each grid pair to the best predecessor among diagonal, left, and up moves. Record back-pointers and trace the cheapest path from the final pair. An optional index window constrains how far points can move.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/074-dynamic-time-warping/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "mean_squared_cost_unaligned": 0.4136,
      "mean_squared_cost_warped": 0.0022,
      "path_length": 102,
      "largest_index_displacement": 19
    }

</details>

## Reading the result

Warping recovers the similarity of the common curve despite one series’ delay. The path length and maximum displacement indicate the amount of repeated matching.

## Use it in your own project

Call `dtw(first, second, window=None)` with scalar traces or arrays (time, matched features). It returns a total cost and an array of matched index pairs. tslearn has more constraints, metrics, and performance options.

## Limits

The optimal path can align unrelated events, especially with a wide window. Check known landmarks and compare alternatives with the same path and cost normalisation.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
