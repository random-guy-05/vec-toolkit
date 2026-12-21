# Methods Kit 018 — Scaling and clipping genes before PCA: what it does to rare-cell genes

**Area:** preprocessing · **Kind:** teach · **Runtime:** ~2 s · **Dependencies:** NumPy

Before PCA, log-normalised expression is centred, often scaled so that every gene has unit variance, and in some pipelines clipped at a maximum scaled value (10 by default in Seurat's `ScaleData`). Each step changes which genes the principal components listen to. This item plants a rare cell type that differs from its parent type by four marker genes and shows, with closed forms and a sweep over the rare type's size, when the rare type is visible in the top PCs and when scaling or clipping hides it.

**Background:** Standardising variables before PCA, Jolliffe, *Principal Component Analysis*, Springer 2002; scaling with a maximum value as in Seurat (Satija et al., Nature Biotechnology 2015) and Scanpy's `pp.scale(max_value=...)` (Wolf, Angerer & Theis, Genome Biology 2018); the bound on a standardised value is Samuelson's inequality (Samuelson, JASA 1968). This is a teaching demonstration, not a reimplementation of either package.

## Where it helps
Any scRNA-seq or imaging-panel analysis that looks for small populations: primordial germ cells, early progenitors, rare endocrine or neural-crest-derived cells in an embryo atlas. If the rare cells do not separate in PCA they will not form a cluster, and no later step brings them back. Run `compare` on your own matrix with a few planted rare cells (copy cells from a parent type and add marker counts) to see whether your scaling settings keep them.

## How it works
- **Centring only.** PCA maximises variance, so it weights each gene by its variance. A marker expressed at level `a` in a fraction `p` of cells has variance about `a^2 p (1-p)`, tiny when `p` is small, so it barely enters the top PCs.
- **Scaling.** Dividing by the standard deviation gives every gene variance 1. For an on/off gene the expressing cells then sit at `z = sqrt((1-p)/p)` and the others at `-sqrt(p/(1-p))`, independent of `a`. The rare markers now carry as much weight as any other gene, and because they move together their shared direction stands out in PCA. The price is that noisy, uninformative genes are also raised to variance 1.
- **Clipping at `c`.** Setting `z = min(z, c)` bites on an on/off gene exactly when `p < 1/(1+c^2)`, which is 0.0099 for `c = 10`. A two-point distribution with values `u` and `v` has variance `p(1-p)(u-v)^2`, so after clipping the gene keeps variance `p(1-p)(c + sqrt(p/(1-p)))^2`: about 0.5 at `p = 0.005` and 0.25 at `p = 0.0025`. For noisy markers the loss is smaller, because some rare cells have low counts and stay under the clip.
- **A clip that never bites.** By Samuelson's inequality no standardised value (population sd) can exceed `sqrt(n-1)`, so `c >= sqrt(n-1)` is the same as no clipping. A fixed `c = 10` is therefore a stronger choice in a 100,000-cell dataset than in a 500-cell one.

The sweep uses 2,000 cells, 800 genes, three abundant types and a rare sub-type of 5, 10, 20 or 40 cells. For each preparation it reports the mean fraction of each rare cell's 5 nearest neighbours in 10-PC space that are rare (`rare_neighbour_purity`), how much of the unit "all markers up" direction lies inside the top 10 PCs (`marker_direction_capture`), and the mean variance of the marker genes in the matrix fed to PCA.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/018-scaling-and-clipping-before-pca/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "018-scaling-and-clipping-before-pca",
      "seed": 7,
      "cells": 2000,
      "genes": 800,
      "markers": 4,
      "pcs": 10,
      "clip_bites_below_fraction": 0.0099,
      "on_off_gene_closed_form": {
        "p_0.0025": {
          "z_of_expressing_cells": 19.97,
          "variance_after_clip_10": 0.252
        },
        "p_0.005": {
          "z_of_expressing_cells": 14.11,
          "variance_after_clip_10": 0.505
        },
        "p_0.01": {
          "z_of_expressing_cells": 9.95,
          "variance_after_clip_10": 1.0
        },
        "p_0.02": {
          "z_of_expressing_cells": 7.0,
          "variance_after_clip_10": 1.0
        }
      },
      "sweep": {
        "n_rare_5": {
          "rare_fraction": 0.0025,
          "center_only": {
            "rare_neighbour_purity": 0.0,
            "marker_direction_capture": 0.0,
            "mean_marker_variance": 0.01
          },
          "scaled": {
            "rare_neighbour_purity": 1.0,
            "marker_direction_capture": 0.675,
            "mean_marker_variance": 1.0
          },
          "scaled_clip_10": {
            "rare_neighbour_purity": 0.35,
            "marker_direction_capture": 0.039,
            "mean_marker_variance": 0.671
          },
          "scaled_clip_sqrt_n": {
            "rare_neighbour_purity": 1.0,
            "marker_direction_capture": 0.675,
            "mean_marker_variance": 1.0
          }
        },
        "n_rare_10": {
          "rare_fraction": 0.005,
          "center_only": {
            "rare_neighbour_purity": 0.02,
            "marker_direction_capture": 0.0,
            "mean_marker_variance": 0.015
          },
          "scaled": {
            "rare_neighbour_purity": 0.98,
            "marker_direction_capture": 0.757,
            "mean_marker_variance": 1.0
          },
          "scaled_clip_10": {
            "rare_neighbour_purity": 0.88,
            "marker_direction_capture": 0.366,
            "mean_marker_variance": 0.721
          },
          "scaled_clip_sqrt_n": {
            "rare_neighbour_purity": 0.98,
            "marker_direction_capture": 0.757,
            "mean_marker_variance": 1.0
          }
        },
        "n_rare_20": {
          "rare_fraction": 0.01,
          "center_only": {
            "rare_neighbour_purity": 0.02,
            "marker_direction_capture": 0.001,
            "mean_marker_variance": 0.029
          },
          "scaled": {
            "rare_neighbour_purity": 1.0,
            "marker_direction_capture": 0.823,
            "mean_marker_variance": 1.0
          },
          "scaled_clip_10": {
            "rare_neighbour_purity": 1.0,
            "marker_direction_capture": 0.79,
            "mean_marker_variance": 0.903
          },
          "scaled_clip_sqrt_n": {
            "rare_neighbour_purity": 1.0,
            "marker_direction_capture": 0.823,
            "mean_marker_variance": 1.0
          }
        },
        "n_rare_40": {
          "rare_fraction": 0.02,
          "center_only": {
            "rare_neighbour_purity": 0.035,
            "marker_direction_capture": 0.007,
            "mean_marker_variance": 0.055
          },
          "scaled": {
            "rare_neighbour_purity": 1.0,
            "marker_direction_capture": 0.803,
            "mean_marker_variance": 1.0
          },
          "scaled_clip_10": {
            "rare_neighbour_purity": 1.0,
            "marker_direction_capture": 0.802,
            "mean_marker_variance": 0.994
          },
          "scaled_clip_sqrt_n": {
            "rare_neighbour_purity": 1.0,
            "marker_direction_capture": 0.803,
            "mean_marker_variance": 1.0
          }
        }
      }
    }

</details>

## Reading the result
With centring only, the rare type never shows up: the four markers have variance 0.01 to 0.055, the top 10 PCs contain essentially none of the marker direction (capture at most 0.007), and the rare cells' nearest neighbours are almost all parent-type cells (purity 0.0 to 0.035), even at 40 cells. Scaling fixes this at every size: marker variance 1, capture 0.675 to 0.823, purity 0.98 to 1.0.

Clipping at 10 is harmless at 20 and 40 cells (fractions 0.01 and 0.02, at or above the 0.0099 threshold): capture 0.79 and 0.802 against 0.823 and 0.803. At 10 cells (fraction 0.005) the markers keep variance 0.721, capture drops from 0.757 to 0.366 and purity from 0.98 to 0.88. At 5 cells (fraction 0.0025) the markers keep variance 0.671, the marker direction almost leaves the top PCs (capture 0.039) and purity falls from 1.0 to 0.35: the rare type is lost. The closed form for clean on/off genes predicts variances of 0.505 and 0.252 at these fractions; the noisy markers lose less because some rare cells have low counts and are not clipped. Clipping at `sqrt(n-1)` reproduces the unclipped numbers exactly, as Samuelson's inequality guarantees.

## Use it in your own project
- `scale_genes(Y, clip=None)` and `prepare(Y, mode, clip=10.0)` take a `(cells, genes)` log-normalised array; `mode` is `"center"`, `"scale"` or `"clip"`.
- `pca(Z, k)` returns `(scores, loadings)`; `rare_neighbour_purity(scores, is_rare, k=5)` and `direction_capture(loadings, gene_idx)` measure whether a known group of cells or genes is visible.
- `binary_gene_z(p)`, `clip_fraction_threshold(c)` and `clipped_binary_variance(p, c)` give the closed forms, so you can work out which population sizes a given clip value will damage in your dataset.

A practical rule from the closed forms: if you clip, choose `c` from the smallest population you care about, `c >= sqrt((1-p_min)/p_min)`, or use `c = sqrt(n)` to keep only the protection against single-cell outliers that the inequality cannot give. With large data run the same steps in Scanpy (`sc.pp.scale(adata, max_value=...)`, `sc.tl.pca`) or Seurat (`ScaleData(clip.max = ...)`); Pearson residuals (item 002) have their own clip at `sqrt(n)` for the same reason.

## Limits
The rare type differs only by four co-expressed markers with Poisson noise; real rare types also differ in many weak genes, which helps centring-only PCA. Purity is measured with true labels, not with a clustering. The demo uses population standard deviations; with `ddof=1` the numbers shift slightly. Scaling also raises uninformative genes to unit variance, which is why scaling is normally applied after selecting variable genes (items 004 and 005).

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
