# Toolkit 115 — Build an exact fixed-radius neighbour graph with a NumPy grid hash

**Area:** geometry · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Radius-neighbourhood composition, Moran's I, variograms and density checks all start from "every pair of cells closer than r". Brute force needs n^2/2 distances, which is about 3 x 10^8 for a 25,000-cell heart and grows quadratically. This item gives a vectorised NumPy grid hash that returns exactly the brute-force edge set while evaluating about 92 candidate distances per cell. It also gives closed forms for the expected degree, so you can tell a density problem from a boundary effect.

## Why it matters for the next edition
Neighbourhood-based geometry scores and local diagnostics for 3D embryo and heart predictions need radius graphs on tens of thousands of cells, often many times (per radius, per candidate file, per bootstrap). Without SciPy's KD-tree, people fall back to O(n^2) loops or subsample. Both change the answer or the turnaround time. Exactness matters too: the graph should not depend on the algorithm.

## What the tool does
`radius_pairs(X, r, box=None)`:
1. Bin cells into cubes of side >= r. Integer cube coordinates are packed into one int64 key; cells are sorted by key and `np.unique` gives each cube's start and count.
2. For each of the 27 neighbouring offsets, look up the neighbour cube with `searchsorted`, expand every (cell, neighbour-cube) pair into candidate pairs with `repeat`/`cumsum` (no Python loop over cells), keep i < j, and test d^2 <= r^2 (inclusive).
3. With `box=L`, coordinates wrap into [0, L)^3 and distances use the minimum image. This needs at least 3 cubes per axis, so no neighbour cube is visited twice.

Helpers: `brute_pairs` (reference), `degrees`, `to_csr` (symmetric CSR), and two closed forms:
- periodic cube: E[degree] = (n - 1) * (4/3 pi r^3) / L^3 exactly, with Var/mean = 1 - p (binomial);
- a cell at distance d < r from a flat boundary keeps the fraction 1 - pi h^2 (3r - h) / (3 * 4/3 pi r^3), h = r - d, of its ball. That fraction is 1/2 on the boundary.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/115-grid-hash-radius-graph/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "115-grid-hash-radius-graph",
      "seed": 7,
      "radius_um": 15.0,
      "box_um": 300.0,
      "exactness_vs_brute_force": {
        "n_cells": 3374,
        "edges_grid_hash": 21432,
        "edges_brute_force": 21432,
        "identical_edge_sets": true,
        "max_distance_diff": 0.0,
        "candidate_distances_evaluated": 256298,
        "brute_force_distances": 5690251
      },
      "periodic_box": {
        "n_cells": 27000,
        "mean_degree": 14.1524,
        "expected_mean_degree": 14.1366,
        "degree_variance_over_mean": 1.002,
        "candidates_per_cell": 92.19,
        "brute_force_pairs_per_cell": 13499.5
      },
      "open_box_boundary_effect": {
        "frac_cells_within_r_of_a_face": 0.2657,
        "by_distance_to_face_over_r": {
          "0.00-0.10": {
            "n": 650,
            "mean_degree_over_interior_expectation": 0.521,
            "closed_form_mean_over_bin": 0.538
          },
          "0.20-0.30": {
            "n": 664,
            "mean_degree_over_interior_expectation": 0.678,
            "closed_form_mean_over_bin": 0.684
          },
          "0.45-0.55": {
            "n": 665,
            "mean_degree_over_interior_expectation": 0.833,
            "closed_form_mean_over_bin": 0.843
          },
          "0.70-0.80": {
            "n": 643,
            "mean_degree_over_interior_expectation": 0.92,
            "closed_form_mean_over_bin": 0.957
          },
          "1.20-3.00": {
            "n": 9267,
            "mean_degree_over_interior_expectation": 1.013,
            "closed_form_mean_over_bin": 1.0
          }
        }
      }
    }

## Reading the result
- On the 3374-cell subset, the grid hash and brute force return the same 21,432 edges with identical distances. The hash evaluated 256,298 candidate distances against 5,690,251 for brute force (about 22x fewer). The gap grows with n.
- In the periodic box (27,000 cells, about 1 cell per 1000 µm^3, r = 15 µm), the mean degree is 14.15 against the exact 14.14, and Var/mean = 1.002 (binomial). Each cell evaluates 92 candidates, against 13,500 for brute force.
- In the open box, 27% of cells are within r of a face, and those cells lose neighbours as the formula predicts. Cells within 0.1 r of a face have 0.52 of the interior degree (formula 0.54), at 0.5 r 0.83 (0.84), and between 1.2 r and 3 r from the face 1.01 (1.0). Any raw neighbour count near a tissue boundary carries this geometric deficit. Use fractions (as composition metrics do) or correct for it.

## Use it on your own predictions
    from tool import radius_pairs, degrees, to_csr
    i, j, d = radius_pairs(xyz_um, r=15.0)          # unordered pairs i < j, distances d
    deg = degrees(len(xyz_um), i, j)
    indptr, indices, dist = to_csr(len(xyz_um), i, j, d)
Coordinates must be in consistent units. Memory is about 92 candidates per cell at 14 neighbours, one offset at a time. For very dense data with large r, process the cells in chunks.

## Limits
- Only fixed-radius neighbourhoods. kNN needs a different stopping rule; use a radius that is safely large, then truncate.
- The open-box grid spans the bounding box. For very elongated or sparse clouds most cubes are empty, which costs nothing but makes the keys large (int64 limits about 2 x 10^6 cubes per axis).
- The closed forms assume uniform density. Real tissue is not uniform, so a deviation from them is a density signal, not an error.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
