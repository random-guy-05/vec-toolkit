# Methods Kit 063 — Detecting branch points on a kNN graph

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Developmental data branch: one progenitor, several fates. Before fitting separate trajectories per branch you need to know how many branches there are and where they split. This item finds them with graph geodesics only: the farthest cell from the root is a tip, the cell farthest from the tree built so far is the next tip, and the tree node closest to that tip is where the new branch leaves.

**Background:** Shortest-path tree and tip detection on kNN graphs, as used in trajectory-inference tools; the branch rule here is in the spirit of the geodesic branching of Haghverdi et al., Nature Methods 2016, and of graph-based trajectory methods such as Monocle and Slingshot. A minimal NumPy implementation of the idea, not a reimplementation of any of them.

## Where it helps
- Splitting a lineage into branches before ordering, velocity or fate analysis (items 061, 067).
- Locating a bifurcation in space as well as in expression, for example the junction where a neural tube or limb bud splits, using 3D cell coordinates.
- Sanity checking an automatic clustering: the number of tips should match the number of terminal cell types you expect.

## How it works
Build the symmetric kNN graph with Euclidean edge lengths. Run Dijkstra from the root to get geodesic distance `g` and set a cutoff of `min_branch_frac * max(g)`. Put the root in a tree set. Repeat: run a multi-source Dijkstra from the tree set; the node with the largest distance is the next tip if that distance exceeds the cutoff; follow the Dijkstra parents from the tip back to the tree, add that path to the tree, and record the tree node reached as the branch point. The first tip has no branch point (it hangs off the root).

The cutoff is the one choice that matters: it is the shortest side branch you are willing to call a real branch.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/063-branch-points-knn-graph/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "063-branch-points-knn-graph",
      "seed": 7,
      "y_shape": {
        "n_cells": 900,
        "n_tips_found": 2,
        "n_branch_points": 1,
        "branch_point_distance_to_true_junction": [
          0.0259
        ],
        "tip_positions": [
          [
            -0.66,
            0.8
          ],
          [
            0.67,
            0.77
          ]
        ]
      },
      "y_shape_rooted_at_arm_end": {
        "n_branch_points": 1,
        "branch_point_distance_to_true_junction": [
          0.0769
        ]
      },
      "comb_shape": {
        "n_branch_points": 2,
        "nearest_true_junction_distance": [
          0.0207,
          0.0479
        ]
      },
      "unbranched_line": {
        "n_tips_found": 1,
        "n_branch_points": 0
      }
    }

## Reading the result
On a Y of 900 cells rooted at the stem, the method finds 2 tips (near (-0.66, 0.80) and (0.67, 0.77)) and 1 branch point 0.0259 from the true junction. Rooted at the end of one arm instead, it still finds 1 branch point, 0.0769 from the junction. On a comb with two side branches it finds 2 branch points, 0.0207 and 0.0479 from the two true junctions. On an unbranched line it finds 1 tip and 0 branch points.

## Use it in your own project
    from tool import knn_graph, find_tips_and_branches
    adj = knn_graph(X, k=10)                       # X: (n_cells, d)
    res = find_tips_and_branches(adj, root, min_branch_frac=0.2)
    res['tips'], res['branch_points']              # cell indices

Use a low-dimensional embedding (PCs or diffusion components) so that Euclidean edge lengths mean something. Choose `k` large enough that the graph is connected (the function raises otherwise) but small enough not to short-circuit branches. For large data use a sparse graph and `scipy.sparse.csgraph` or a tool such as PAGA.

## Limits
It assumes a tree, not cycles. Noise cells between branches can create shortcuts when `k` is too high, and thin spurs below the cutoff are ignored by design. The branch point is a cell near the junction, not a fitted location.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
