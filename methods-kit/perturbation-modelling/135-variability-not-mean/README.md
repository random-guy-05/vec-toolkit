# Methods Kit 135 — Perturbations that change variability, not the mean

**Area:** Perturbation modelling · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Some perturbations leave a gene's average expression unchanged but make cells more or less alike, for example when a feedback loop is lost or transcription becomes more bursty. A differential-expression test of the mean is blind to these. This item implements two tests of spread, shows where the popular one on log-normalised data confuses spread with mean, and gives a count-level dispersion test that does not.

**Background:** the Brown-Forsythe test for equality of variances (Brown & Forsythe, Journal of the American Statistical Association 1974); the negative-binomial dispersion as a measure of cell-to-cell variability beyond Poisson noise, as in differential-variability analyses of single-cell data (e.g. Eling et al., Cell Systems 2018, BASiCS). This is a minimal moment-based NumPy test, not BASiCS.

## Where it helps
Perturb-seq or knockout scRNA-seq data where a regulator is suspected to buffer noise; comparing variability of a gene between embryos, stages or spatial domains; checking whether a "no change" gene changed its distribution shape; finding genes that switch from uniform to mosaic expression after a perturbation.

## How it works
Three statistics are computed per gene between perturbed and control cells (400 each):

- Mean test: a Welch t statistic on raw counts or on log1p counts, with a large-sample normal p-value.
- Brown-Forsythe: the Welch t statistic on |x - median of the cell's own group|, computed on log1p counts. Centring on each group's median makes it ignore location, but on log counts the spread itself depends on the mean (Poisson noise plus the log transform), so a pure mean change can look like a spread change.
- Dispersion test: for counts with mean m and variance m + phi m^2, each cell contributes r = ((x - m)^2 - x) / m^2 with m its own group's mean. E[r] = phi in each group whatever the mean, so a Welch t test on r compares dispersions with mean shifts removed. A label permutation test would not be valid for this question: when means differ the labels are not exchangeable, and mean-only genes get called.

Calls use Benjamini-Hochberg at q = 0.05. The data have 60 mean-only genes (1.8-fold, phi 0.1), 60 dispersion-only genes (phi 0.1 to 0.6, same mean) and 180 null genes, means between 1 and 6 UMIs per cell.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/135-variability-not-mean/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "135-variability-not-mean",
      "seed": 7,
      "setting": {
        "cells_per_group": 400,
        "genes": {
          "mean_only": 60,
          "dispersion_only": 60,
          "null": 180
        },
        "mean_fold": 1.8,
        "dispersion_control": 0.1,
        "dispersion_perturbed": 0.6,
        "bh_q": 0.05
      },
      "fraction_called_by_gene_type": {
        "mean_test_welch_on_counts": {
          "mean": 1.0,
          "disp": 0.017,
          "null": 0.006
        },
        "mean_test_welch_on_log": {
          "mean": 1.0,
          "disp": 0.6,
          "null": 0.028
        },
        "brown_forsythe_on_log": {
          "mean": 0.15,
          "disp": 0.917,
          "null": 0.011
        },
        "nb_dispersion_test": {
          "mean": 0.017,
          "disp": 0.983,
          "null": 0.0
        }
      },
      "median_log_dispersion_ratio": {
        "mean": 0.008,
        "disp": 1.796,
        "null": 0.021
      },
      "true_log_dispersion_ratio_disp_genes": 1.792
    }

## Reading the result
The mean test on raw counts calls all mean-only genes and only 1.7% of dispersion-only genes, as it should: their means did not move. The same test on log1p counts calls 60% of the dispersion-only genes, because a wider distribution has a lower average log (Jensen's inequality). A "mean change" found on log data can therefore be a change in variability. Brown-Forsythe on log counts finds 91.7% of dispersion-only genes but also calls 15% of mean-only genes. The count-level dispersion test finds 98.3% of dispersion-only genes, calls 1.7% of mean-only genes and no null genes. Its median log dispersion ratio is 1.796 for dispersion-only genes (true value log 6 = 1.792) and close to zero for the other two groups.

## Use it in your own project
    from tool import dispersion_test, brown_forsythe_t, welch_t, bh
    phi_pert, phi_ctrl, t, p = dispersion_test(pert_counts, ctrl_counts)   # cells x genes integer arrays
    called = bh(p, q=0.05)

Use raw counts of cells with similar sequencing depth; if depth varies, either downsample to equal depth or fit a per-cell size factor (r then uses m * s_cell). Report the mean test and the dispersion test side by side: a gene can change both. For low counts (mean below about 0.5) the moment estimate is noisy; model-based tools (BASiCS in R, or a negative-binomial GLM with a dispersion covariate, e.g. statsmodels in Python) handle that better.

## Limits
The dispersion test assumes a negative-binomial-like mean-variance relation and equal sequencing depth across cells; a change in cell-type composition inside a group also raises dispersion. The normal approximation for the Welch statistic needs a few hundred cells per group; r is heavy-tailed for strongly overdispersed genes. Technical noise that differs between conditions (for example different capture batches) is not separated from biological variability.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
