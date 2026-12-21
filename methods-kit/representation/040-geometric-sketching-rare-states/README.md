# Methods Kit 040 — Geometric sketching versus uniform subsampling for rare states

**Area:** Representation · **Kind:** build · **Runtime:** < 1 s · **Dependencies:** NumPy

Subsample a low-dimensional cell representation by giving occupied regions an equal opportunity to contribute. Compare rare-state coverage with the same number of uniformly selected cells.

**Background** Grid-based coverage inspired by geometric sketching in Hie et al., Cell Systems (2019). The example uses fixed-width boxes.

## Where it helps

Select diverse observations for manual inspection, plotting, or a quick pilot on a large atlas. Small but distinct regions of expression space may otherwise be missed by uniform subsampling.

## How it works

Scale each coordinate by its range and bin the points on a fixed-width grid. Repeatedly visit nonempty boxes in random order, drawing one unused point per box. Draws are without replacement.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/040-geometric-sketching-rare-states/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "original_cells_per_state": [
        500,
        35,
        6
      ],
      "sketch_size": 40,
      "uniform": {
        "average_cells_per_state": [
          37.12,
          2.45,
          0.43
        ],
        "probability_of_including_rarest_state": 0.333
      },
      "geometric": {
        "average_cells_per_state": [
          31.0,
          6.48,
          2.52
        ],
        "probability_of_including_rarest_state": 1.0
      }
    }

</details>

## Reading the result

Geometric sampling includes the rarest planted group more often in this simulation. The resulting sample proportions illustrate the coverage target of the algorithm.

## Use it in your own project

Pass low-dimensional coordinates, a sample size and a seeded generator to sketch. Use returned row indices to extract matched metadata or expression rows. The geosketch package provides a more scalable implementation of geometric sketching.

## Limits

Results depend on coordinate scaling, bin width, and the embedding. Isolated noise can receive disproportionate attention. Use the original representative sample for estimating state prevalence.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
