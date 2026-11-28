# Methods Kit 145 — Mutual-information networks with data-processing-inequality pruning

**Area:** Gene regulatory networks · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A relevance network links every gene pair whose mutual information (MI) is above a cut-off, which includes many indirect links along cascades. This item implements two MI estimators and the ARACNE pruning step, which removes the weakest edge of every triangle, and checks it against a brute-force version on planted gene cascades.

**Background:** ARACNE, Margolin et al., BMC Bioinformatics 2006 (relevance networks: Butte & Kohane, Pacific Symposium on Biocomputing 2000). This is a minimal NumPy implementation of the idea with simpler MI estimators than the original kernel estimator.

## Where it helps
- Regulatory cascades and signalling chains in scRNA-seq or bulk time courses, where indirect correlation is the main source of false edges.
- Dependencies that are nonlinear (a gene that is high at intermediate levels of its regulator), which correlation-based networks miss.
- A cheap, assumption-light first network for a few hundred genes before more specific modelling.

## How it works
1. Estimate MI for every gene pair. `mi_binned` ranks each gene into equal-frequency bins, computes the plug-in MI of the joint histogram and subtracts the Miller-Madow bias (B-1)^2 / (2n). `mi_gaussian_copula` converts each gene to normal scores through its ranks and returns -0.5 log(1 - r^2); it is exact for Gaussian copulas and sees only monotone dependence.
2. Threshold: A_ij = [MI_ij > t].
3. DPI pruning: in each triangle (i, j, k) of A, mark edge (i, j) when MI_ij < (1 - tol) min(MI_ik, MI_jk). All marks are taken from the original graph and removed together. The tolerance protects true edges whose MI is within estimation noise of a competing edge.

The DPI argument holds for a Markov chain, so pruning is right for cascades and wrong when a gene is truly regulated by two parents that are strongly correlated with each other.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/145-mutual-information-network-dpi/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "145-mutual-information-network-dpi",
      "seed": 7,
      "n_cells": 500,
      "n_genes": 34,
      "true_edges": 25,
      "estimator_check": {
        "gaussian_rho_0.6_closed_form_nats": 0.2231,
        "gaussian_copula": 0.2206,
        "binned_miller_madow": 0.1984,
        "quadratic_y=x^2_binned": 1.1232,
        "quadratic_y=x^2_gaussian_copula": 0.0001
      },
      "network_binned": {
        "relevance_network_mi_gt_0.1": {
          "edges": 61,
          "true_positives": 25,
          "precision": 0.4098,
          "recall": 1.0
        },
        "after_dpi": {
          "edges": 25,
          "true_positives": 25,
          "precision": 1.0,
          "recall": 1.0
        }
      },
      "network_gaussian_copula": {
        "relevance_network_mi_gt_0.1": {
          "edges": 65,
          "true_positives": 25,
          "precision": 0.3846,
          "recall": 1.0
        },
        "after_dpi": {
          "edges": 25,
          "true_positives": 25,
          "precision": 1.0,
          "recall": 1.0
        }
      }
    }

## Reading the result
The data are 5 linear cascades of 6 genes (25 true edges) plus 4 unconnected genes, with 500 cells. For a Gaussian pair with rho = 0.6, the closed form is 0.2231 nats; the Gaussian-copula estimate is 0.2206 and the binned estimate 0.1984 (binning loses some information). For y = x^2 plus noise, the binned MI is 1.1232 nats while the Gaussian-copula value is 0.0001: only the binned estimator sees a non-monotone dependence.

With the binned estimator, thresholding at MI > 0.1 gives 61 edges: all 25 true edges (recall 1.0) but precision 0.4098, because genes two or three steps apart in a cascade are still dependent. After DPI pruning with tol = 0.1, 25 edges remain, all true. The Gaussian-copula network goes from 65 edges (precision 0.3846) to the same 25. This is the easy case: the cascade gaps in MI are large.

## Use it in your own project
`mi_matrix(X, estimator, **kw)` takes (cells, genes) and returns the symmetric MI matrix; `threshold_graph(M, t)` and `dpi_prune(M, A, tol)` give the boolean adjacency. Choose the threshold from a permutation null (shuffle each gene across cells and take a high quantile of the MI values), and tol of 0.05 to 0.15. For thousands of genes, use the ARACNe-AP software or a compiled MI estimator; the O(p^3) pruning here is vectorised over one axis only.

## Limits
- MI is symmetric: there is no edge direction.
- Binned estimates need a few hundred cells; with fewer, use the Gaussian-copula estimator.
- DPI also removes true edges that close a feed-forward triangle, so feed-forward loops are systematically lost.
- Ties in the data (zeros in sparse counts) break the rank binning; add a tiny jitter or use only expressed cells.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
