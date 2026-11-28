# Methods Kit 066 — Projecting velocity onto an embedding and the artefacts of kNN smoothing

**Area:** Trajectories, velocity and fate · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

A velocity field lives in gene space; the plot people look at is a field of arrows on a 2D embedding. The step in between is a recipe with its own behaviour. This item implements the recipe (cosines to neighbours, softmax, mean-centred displacement) and measures, on a synthetic trajectory with a known tangent, which properties of the plot reflect the data and which come from the recipe.

**Background:** Velocity projection onto embeddings by cosine transition probabilities, as introduced in La Manno et al., Nature 2018 and used in scVelo (Bergen et al., Nature Biotechnology 2020); kNN smoothing of velocity as in those tools. A minimal NumPy implementation of the idea, not the published software.

## Where it helps
- Reading a velocity stream plot critically in scRNA or spatial data: when is an arrow evidence and when is it decoration?
- Deciding whether to smooth velocity and what that costs near sinks, sources and boundaries.
- Writing your own projection (to a 3D embryo layout, for example) and testing it against a planted tangent.

## How it works
For cell `i` with velocity `v_i` and neighbours `j`, take `cos_ij = cos(v_i, x_j - x_i)` in gene space, `P_ij = softmax_j(10 cos_ij)`, and the arrow `sum_j P_ij d_ij - (1/k) sum_j d_ij`, where `d_ij` is the unit displacement `e_j - e_i` in the embedding. Because the arrow is built from neighbour displacements, it points at cells that exist; because the cosine ignores `|v_i|`, speed is lost. Smoothing replaces `v_i` by the average over `i` and its neighbours.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/066-velocity-embedding-artefacts/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "066-velocity-embedding-artefacts",
      "seed": 7,
      "n_cells": 500,
      "k": 15,
      "noise_free_velocity": {
        "mean_cos_with_true_tangent_inner": 0.989,
        "mean_cos_with_true_tangent_at_both_ends": 0.9494,
        "mean_arrow_length_inner": 0.9963,
        "mean_arrow_length_at_both_ends": 0.9188
      },
      "arrow_length_is_not_speed": {
        "max_abs_arrow_difference_when_velocity_x25": 0.0
      },
      "noisy_velocity": {
        "noise_sd_1x_signal_rms": {
          "cos_inner_raw": 0.9897,
          "cos_inner_smoothed": 0.9888,
          "arrow_length_inner_raw": 0.9867
        },
        "noise_sd_3x_signal_rms": {
          "cos_inner_raw": 0.8688,
          "cos_inner_smoothed": 0.9897,
          "arrow_length_inner_raw": 0.7838
        },
        "noise_sd_6x_signal_rms": {
          "cos_inner_raw": 0.5343,
          "cos_inner_smoothed": 0.9914,
          "arrow_length_inner_raw": 0.6532
        }
      },
      "pure_noise_velocity_control": {
        "mean_cos_inner": 0.0142,
        "mean_abs_cos_inner": 0.9096,
        "mean_arrow_length_inner": 0.5358
      },
      "sink_in_the_middle_noise_1x": {
        "cells_near_sink": 39,
        "cos_near_sink_raw": 0.9843,
        "cos_near_sink_smoothed": 0.7821,
        "cos_elsewhere_smoothed": 0.9888
      }
    }

## Reading the result
Without noise, arrows align with the true tangent (mean cosine 0.989 inside, 0.9494 at the two ends) and are almost unit length (0.9963 inside, 0.9188 at the ends): the arrows at the last cells still point forward at nearly full length although no cell lies ahead. Multiplying velocity by 25 changes the arrows by 0.0, so length is not speed. With pure-noise velocity the mean cosine is 0.0142 but the mean absolute cosine is 0.9096: arrows lie neatly along the trajectory with random sign, at length 0.5358. Noise 3 times the signal gives cosine 0.8688 raw and 0.9897 smoothed. At a sink where two halves flow towards each other, smoothing lowers alignment from 0.9843 to 0.7821 for the 39 cells nearby, while away from the sink smoothed arrows stay at 0.9888.

## Use it in your own project
    from tool import knn_indices, embedding_arrows, smooth_velocity
    nn = knn_indices(X_pcs, k=15)                       # (n, k)
    arrows = embedding_arrows(X_pcs, V_pcs, E, nn)      # V in the same space as X; E: (n, 2) embedding
    arrows_s = embedding_arrows(X_pcs, smooth_velocity(V_pcs, nn), E, nn)

Compare raw and smoothed arrows; where they disagree, the smoothing assumption is being tested. Do not read arrow length as rate. For real data use `scv.tl.velocity_embedding` or CellRank's kernels.

## Limits
One synthetic 1D trajectory; real data have branches, density changes and embedding distortion that add their own artefacts. The softmax scale (10) and the neighbour count `k` change the numbers.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
