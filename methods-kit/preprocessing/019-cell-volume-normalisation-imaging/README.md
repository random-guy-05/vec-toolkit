# Methods Kit 019 — Normalising imaging-based panels by cell volume

**Area:** preprocessing · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

In imaging-based spatial transcriptomics a larger cell holds more transcripts, so raw counts mix cell size with expression. The scRNA-seq default, dividing by total counts, is unreliable on a targeted panel of a few hundred genes, because a cell type that strongly expresses a handful of panel markers has a large total for biological reasons. Dividing by segmented cell volume avoids that, but takes on every segmentation error. This item implements total-count, volume, fitted-power-of-volume and hybrid normalisers and measures each against the known per-cell scale, with closed forms for the biases.

**Background:** Dividing imaging counts by cell volume, as in MERFISH analyses such as Moffitt et al., Science 2018; mRNA numbers scaling with cell volume, Padovan-Merhar et al., Molecular Cell 2015; the attenuation of a slope fitted on a noisy regressor is classical regression dilution (e.g. Fuller, *Measurement Error Models*, Wiley 1987). This is a minimal NumPy illustration of the idea, not the processing pipeline of any of these papers.

## Where it helps
MERFISH, seqFISH, Xenium, CosMx or similar data from embryos and organs, where cell size differs strongly between types (cardiomyocytes against endocardium, neurons against glia, large yolk-rich or polyploid cells against small progenitors). It also applies when you compare expression between regions whose cells differ in size, or between a 3D reconstruction and dissociated scRNA-seq. The hybrid normaliser carries into any project that has a cell-type or cluster label and a volume estimate.

## How it works
Model: counts of gene `g` in cell `c` are `Poisson(e_c * V_c^b * conc_g(type))`, with a per-cell detection efficiency `e_c` and volume `V_c`. The ideal factor is `s_c = e_c V_c^b`.

- **Total counts** `f_c = sum_g x_cg`. Within a type it tracks `s_c` with only Poisson noise, but between types it is off by `log(sum_g conc_g(B) / sum_g conc_g(A))`, the panel composition.
- **Volume** `f_c = V_c` (assumes `b = 1`). Unbiased between types, but within a type it misses the efficiency `e_c` and carries the segmentation error: with log-normal volume error of sd `tau` its log error sd is `sqrt(sd(log e)^2 + tau^2)`.
- **Fitted power** `f_c = V_c^b_hat`, with `b_hat` the pooled within-type slope of log total on log volume. With exact volumes it recovers `b`. With noisy volumes the slope shrinks by `var(log V) / (var(log V) + tau^2)`, so a fitted power is only useful when volumes are accurate.
- **Hybrid** `f_c = total_c * exp(mean over the cell's type of (b log V - log total))`: total counts within each type, rescaled so each type's geometric mean matches its volumes. Its within-type error equals that of total counts exactly, and its between-type error comes from the mean volume error of a type, which averages out over many cells.

The demo uses 1,500 cells, a 150-gene panel and three types with median volumes 1.0, 2.0 and 0.7; the smallest type expresses ten panel genes 20-fold. The same cells are analysed twice, once with exact volumes and once with segmentation error `tau = 0.25`. Gene 0 is a housekeeping gene with equal concentration in every type, so after a correct normalisation its type means agree.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/019-cell-volume-normalisation-imaging/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "019-cell-volume-normalisation-imaging",
      "seed": 7,
      "cells": 1500,
      "panel_genes": 150,
      "true_volume_exponent": 1.0,
      "within_type_log_volume_sd": 0.35,
      "efficiency_log_sd": 0.15,
      "exact_volume": {
        "volume_error_log_sd": 0.0,
        "fitted_exponent": 0.982,
        "predicted_exponent_after_dilution": 1.0,
        "predicted_type_range_log": {
          "none": 1.026,
          "total_counts": 1.147
        },
        "predicted_volume_within_sd": 0.15,
        "factor_error": {
          "none": {
            "type_range_log": 1.031,
            "within_type_log_sd": 0.379
          },
          "total_counts": {
            "type_range_log": 1.149,
            "within_type_log_sd": 0.063
          },
          "volume": {
            "type_range_log": 0.004,
            "within_type_log_sd": 0.156
          },
          "volume_fitted_power": {
            "type_range_log": 0.023,
            "within_type_log_sd": 0.156
          },
          "hybrid": {
            "type_range_log": 0.004,
            "within_type_log_sd": 0.063
          }
        },
        "housekeeping_type_ratio_log": {
          "none": 0.997,
          "total_counts": 1.185,
          "volume": 0.047,
          "volume_fitted_power": 0.042,
          "hybrid": 0.041
        }
      },
      "noisy_segmentation": {
        "volume_error_log_sd": 0.25,
        "fitted_exponent": 0.653,
        "predicted_exponent_after_dilution": 0.662,
        "predicted_type_range_log": {
          "none": 1.026,
          "total_counts": 1.147
        },
        "predicted_volume_within_sd": 0.292,
        "factor_error": {
          "none": {
            "type_range_log": 1.031,
            "within_type_log_sd": 0.379
          },
          "total_counts": {
            "type_range_log": 1.149,
            "within_type_log_sd": 0.063
          },
          "volume": {
            "type_range_log": 0.021,
            "within_type_log_sd": 0.296
          },
          "volume_fitted_power": {
            "type_range_log": 0.349,
            "within_type_log_sd": 0.254
          },
          "hybrid": {
            "type_range_log": 0.021,
            "within_type_log_sd": 0.063
          }
        },
        "housekeeping_type_ratio_log": {
          "none": 0.997,
          "total_counts": 1.185,
          "volume": 0.043,
          "volume_fitted_power": 0.323,
          "hybrid": 0.037
        }
      }
    }

## Reading the result
Without normalisation the type means of the log factor error span 1.031 (closed form 1.026): the large type looks almost three times as "expressed" as the small one. Total counts remove nearly all within-type error (sd 0.063) but leave a type range of 1.149 (closed form 1.147), slightly worse than doing nothing, because the small type's ten 20-fold markers inflate its totals. On the housekeeping gene this shows up as a spurious log ratio of 1.185 between types.

With exact volumes, volume normalisation is unbiased (range 0.004) with within-type sd 0.156, close to the planted efficiency sd of 0.15. The fitted exponent is 0.982 against the true 1.0. The hybrid is unbiased (0.004) and as precise as total counts (0.063).

With segmentation error of sd 0.25 the volume normaliser stays unbiased between types (0.021) but its within-type sd rises to 0.296, matching `sqrt(0.15^2 + 0.25^2) = 0.292`. The fitted exponent falls to 0.653, as regression dilution predicts (0.662), and normalising by that power reintroduces a type range of 0.349 and a housekeeping ratio of 0.323. The hybrid is unaffected within types (0.063) and keeps a small range (0.021), because the volume error averages out over each type's cells. The housekeeping ratios of about 0.04 for volume and hybrid are sampling noise of that gene's counts.

## Use it in your own project
- `library_size_factors(X)`, `volume_factors(volume, b=1.0)` and `hybrid_factors(X, volume, labels, b=1.0)` take a `(cells, genes)` count array, a length-`cells` volume vector and integer cluster labels, and return positive factors with geometric mean 1. Divide counts by the factor, then log-transform.
- `fit_volume_exponent(X, volume, labels)` estimates how counts scale with volume; trust it only if your volumes are accurate, and compare it to the dilution formula.
- `evaluate(f, s_true, labels)` works on simulations where the true scale is known; on real data use a gene expected to be constant across types (as `housekeeping_type_ratio_log` does) or spike-in style controls.

Labels can come from a first clustering on total-count-normalised data; the hybrid then uses them only to set each cluster's overall scale. If your segmentation gives 2D areas from one optical section, the volume of the imaged slab, not the whole cell, is what the counts follow. For large datasets the same operations are a few lines in Scanpy or Squidpy once the volume is stored per cell.

## Limits
Volumes and efficiencies are log-normal and independent of each other, with no transcripts lost to neighbouring cells (see item 020). Real detection efficiency can vary with depth in the tissue or across fields of view, which neither volume nor the hybrid removes between types. The housekeeping check assumes such a gene exists in your panel. The hybrid needs labels and enough cells per label for the mean volume error to average out.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
