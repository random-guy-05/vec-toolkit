# Methods Kit 092 — Graph-Laplacian smoothing of spatial expression and detecting over-smoothing

**Area:** spatial-methods · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Smooth spatial expression by penalising differences between neighbouring observations. A planted boundary shows how denoising and preserving local contrast can favour different smoothing strengths.

**Background:** Graph Laplacian regularisation, Belkin, Niyogi & Sindhwani, JMLR 2006. This example implements a quadratic objective on a spatial graph.

## Where it helps

Use the method to denoise cell or spot measurements along an existing neighbourhood graph. Inspect known tissue interfaces and sharp gradients before using smoothed values downstream.

## How it works

Build a symmetric adjacency W and Laplacian L = diag(W1) − W. Minimising squared deviation from the input plus λ times the Laplacian roughness gives (I + λL)z = y. This progressively shrinks high-frequency graph modes.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/092-laplacian-smoothing-oversmoothing/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "092-laplacian-smoothing-oversmoothing",
      "seed": 7,
      "truth_boundary_contrast": 1.0,
      "results_by_strength": {
        "0.0": {
          "mse": 0.1129,
          "mean_boundary_contrast": 1.1453,
          "mean_squared_edge_difference": 0.271
        },
        "0.3": {
          "mse": 0.0366,
          "mean_boundary_contrast": 0.7472,
          "mean_squared_edge_difference": 0.0639
        },
        "1.0": {
          "mse": 0.025,
          "mean_boundary_contrast": 0.4795,
          "mean_squared_edge_difference": 0.0198
        },
        "5.0": {
          "mse": 0.0388,
          "mean_boundary_contrast": 0.2257,
          "mean_squared_edge_difference": 0.0049
        },
        "50.0": {
          "mse": 0.1387,
          "mean_boundary_contrast": 0.0571,
          "mean_squared_edge_difference": 0.0005
        }
      }
    }

</details>

## Reading the result

Mean squared error bottoms out near strength 1.0 while the estimated boundary contrast has already fallen below half the true value. Stronger smoothing keeps decreasing edge roughness and eventually increases error.

## Use it in your own project

Build `laplacian(n, edges, weights=None)`, then pass an (n,) vector or (n, genes) matrix to `smooth(values, graph_laplacian, strength)`. Use SciPy sparse linear solves for large graphs, and define edges around physical barriers explicitly.

## Limits

Dense storage scales quadratically with cell count. The method assumes differences across edges can be shrunk, which can change biological covariance and downstream uncertainty.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
