# Methods Kit 143 — Graphical lasso from scratch by coordinate descent

**Area:** Gene regulatory networks · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

The graphical lasso estimates a sparse precision matrix, so that zeros mean "no direct link given all other genes". This item implements the block coordinate descent algorithm with a plain lasso inner loop, checks the optimality conditions numerically, and recovers a planted network over a lambda path.

**Background:** Friedman, Hastie & Tibshirani, "Sparse inverse covariance estimation with the graphical lasso", Biostatistics 2008; the penalised Gaussian likelihood formulation also appears in Banerjee, El Ghaoui & d'Aspremont (2008). A minimal NumPy implementation of the idea, not of the published glasso software.

## Where it helps
- Direct-link networks from a modest number of genes (tens to a few hundred) measured across tens to hundreds of cells or conditions, where plain partial correlation is noisy.
- Choosing a sparse network by sweeping lambda and keeping the edges that appear first.
- Conditional-independence structure among cell-state markers, or among spatial neighbourhood compositions.

## How it works
Maximise log det Theta - trace(S Theta) - lambda sum|Theta_ij|. Let W be the current estimate of the covariance, initialised to S + lambda I. For each gene j in turn:
1. Solve the lasso problem min over b of 0.5 b' W11 b - s12' b + lambda |b|_1, where W11 is W without row and column j and s12 is the j-th column of S without entry j. The inner solver is cyclic coordinate descent with soft-thresholding.
2. Set the j-th row and column of W to W11 b.

Repeat sweeps until W stops moving. Then Theta_jj = 1 / (W_jj - w12' b) and Theta_ij = -b_i Theta_jj. At the optimum, W is the inverse of Theta, W_jj = S_jj + lambda, and off-diagonal entries satisfy W_ij - S_ij = lambda sign(Theta_ij) where Theta_ij is non-zero, and |W_ij - S_ij| <= lambda where it is zero. `kkt_violation` checks all of these. Work on the correlation matrix so one lambda is comparable across genes.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/143-graphical-lasso-coordinate-descent/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "143-graphical-lasso-coordinate-descent",
      "seed": 7,
      "n_genes": 24,
      "n_cells": 50,
      "true_edges": 20,
      "max_abs_diff_from_plain_inverse_at_lambda_0": 1e-06,
      "by_lambda": {
        "lambda=0.05": {
          "edges_found": 194,
          "true_positives": 20,
          "false_positives": 174,
          "outer_sweeps": 6,
          "kkt_violation": 1e-09
        },
        "lambda=0.10": {
          "edges_found": 138,
          "true_positives": 20,
          "false_positives": 118,
          "outer_sweeps": 6,
          "kkt_violation": 0.0
        },
        "lambda=0.20": {
          "edges_found": 54,
          "true_positives": 19,
          "false_positives": 35,
          "outer_sweeps": 6,
          "kkt_violation": 0.0
        },
        "lambda=0.30": {
          "edges_found": 18,
          "true_positives": 12,
          "false_positives": 6,
          "outer_sweeps": 4,
          "kkt_violation": 0.0
        },
        "lambda=0.50": {
          "edges_found": 0,
          "true_positives": 0,
          "false_positives": 0,
          "outer_sweeps": 2,
          "kkt_violation": 0.0
        }
      },
      "path_auc_edge_recovery": 0.9606,
      "plain_inverse_auc": 0.8445
    }

## Reading the result
With 24 genes, 50 cells and 20 true edges, a tiny penalty (lambda = 1e-9) reproduces the plain inverse of the correlation matrix to within 1e-06, as it should. As lambda grows the network thins out: 194 edges at lambda = 0.05 (all 20 true edges found, 174 false), 54 edges at 0.20 (19 true, 35 false), 18 at 0.30 (12 true, 6 false), and none at 0.50. The largest violation of the optimality conditions is 1e-09 or smaller at every lambda, and each solve takes 2 to 6 sweeps. Ranking edges by the largest lambda at which they survive gives an AUC of 0.9606, against 0.8445 for ranking by the absolute plain inverse, which is unstable with 50 cells for 24 genes.

## Use it in your own project
`graphical_lasso(S, lam)` takes a (genes, genes) covariance or correlation matrix and returns (Theta, W, sweeps). Use `np.corrcoef(X.T)` on standardised expression. To pick lambda, use `path_edge_scores(S, grid)`, which ranks each edge by the largest lambda at which it survives, or choose lambda by held-out likelihood. For several thousand genes use a compiled implementation such as scikit-learn's GraphicalLasso, or the glasso R package.

## Limits
- The pure-Python inner loop is for clarity: it handles tens of genes in a second, not thousands.
- It assumes roughly Gaussian data; transform counts first.
- It penalises the diagonal as well, as in the original algorithm; some packages do not.
- The output is an undirected conditional-dependence graph, not a regulatory direction.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
