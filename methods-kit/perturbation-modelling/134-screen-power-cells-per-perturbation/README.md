# Methods Kit 134 — Power of a perturbation screen: cells per perturbation

**Area:** Perturbation modelling · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

How many cells per perturbation does a single-cell screen need to see a given change in a gene? The answer depends mostly on how many UMIs the gene gets per cell, on its overdispersion and on how many genes you test. This item gives the closed-form power and sample size for a Wald test of a log fold change on negative-binomial counts, and checks the formula against simulated screens.

**Background:** the standard two-sample sample-size formula for a Wald test (e.g. Cohen, Statistical Power Analysis for the Behavioral Sciences, 1988), with the negative-binomial (gamma-Poisson) variance commonly used for single-cell counts. A minimal NumPy implementation, not a published screen-design tool.

## Where it helps
Planning cells per guide in Perturb-seq, CROP-seq or arrayed single-cell screens; choosing between more perturbations and more cells per perturbation; deciding how many control cells to collect; checking after a screen whether a "no effect" call for a lowly expressed gene meant anything. The same calculation applies to pseudobulk comparisons of embryos or tissue regions if mu is replaced by the pseudobulk mean and phi by the between-sample dispersion.

## How it works
For counts with mean mu and variance mu + phi mu^2, the delta method gives var(log mean over n cells) ≈ (1/mu + phi) / n. The estimated log fold change between n perturbed cells (mean mu e^lfc) and r n control cells (mean mu) has

    se = sqrt((1/(mu e^lfc) + phi) / n + (1/mu + phi) / (r n))
    power = Phi(|lfc|/se - z) + Phi(-|lfc|/se - z),   z = z_(1 - alpha/2)
    n = (z_(1 - alpha/2) + z_power)^2 * n var(lfc_hat) / lfc^2.

Two terms matter. 1/mu is Poisson sampling noise, which dominates for genes with fewer than about 1/phi UMIs per cell; phi is biological overdispersion, which no depth removes. Testing m genes shrinks alpha (here Bonferroni, 0.05/m), which raises n by the ratio of (z_alpha + z_power)^2. Extra control cells help until the perturbed arm dominates the variance: as r grows, n falls to the value with a noise-free control mean.

The simulation draws gamma-Poisson counts, estimates the dispersion from the data by moments, and counts how often the Wald test rejects.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/134-screen-power-cells-per-perturbation/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "134-screen-power-cells-per-perturbation",
      "seed": 7,
      "setting": {
        "fold_change": 1.5,
        "dispersion_phi": 0.2,
        "genes_tested": 2000,
        "bonferroni_alpha": 2.5e-05
      },
      "cells_per_perturbation_by_expression": [
        {
          "mean_umi_per_cell": 0.1,
          "cells_needed_power_0.8_bonferroni": 2655,
          "cells_needed_power_0.8_single_test": 815,
          "power_at_100_cells": 0.001
        },
        {
          "mean_umi_per_cell": 0.5,
          "cells_needed_power_0.8_bonferroni": 581,
          "cells_needed_power_0.8_single_test": 179,
          "power_at_100_cells": 0.017
        },
        {
          "mean_umi_per_cell": 2.0,
          "cells_needed_power_0.8_bonferroni": 192,
          "cells_needed_power_0.8_single_test": 59,
          "power_at_100_cells": 0.286
        }
      ],
      "formula_vs_simulation_alpha_0.05": [
        {
          "mean_umi_per_cell": 0.5,
          "cells": 150,
          "power_formula": 0.729,
          "power_simulated": 0.744
        },
        {
          "mean_umi_per_cell": 2.0,
          "cells": 60,
          "power_formula": 0.807,
          "power_simulated": 0.822
        },
        {
          "mean_umi_per_cell": 0.5,
          "cells": 400,
          "power_formula": 0.987,
          "power_simulated": 0.985
        }
      ],
      "more_control_cells_mean_0.5": [
        {
          "control_to_perturbed_ratio": 1,
          "cells_needed": 581
        },
        {
          "control_to_perturbed_ratio": 4,
          "cells_needed": 324
        },
        {
          "control_to_perturbed_ratio": 20,
          "cells_needed": 256
        }
      ]
    }

## Reading the result
For a 1.5-fold change with dispersion 0.2 and 2000 genes tested, a gene with 2 UMIs per cell needs 192 cells per perturbation for 80% power, one with 0.5 UMIs needs 581 and one with 0.1 UMIs needs 2655. At 100 cells per perturbation, a common screen size, power is 0.286 even for the well-expressed gene. Without the multiple-testing correction the numbers drop by a factor of about 3.3 (59, 179, 815 cells). The formula agrees with simulation to within 0.02 (0.729 vs 0.744, 0.807 vs 0.822, 0.987 vs 0.985). Collecting 4 times as many control cells cuts the requirement from 581 to 324 perturbed cells, and 20 times only to 256: past a few-fold excess, controls stop helping.

## Use it in your own project
    from tool import power, cells_needed, wald_se, simulated_power
    power(n, lfc, mu, phi, alpha=0.05, ratio=1.0)          # lfc is a natural-log fold change
    cells_needed(lfc, mu, phi, alpha=0.05/n_genes, target=0.8, ratio=1.0)

Estimate mu per gene as the mean UMI count per control cell at your planned sequencing depth (scale from a pilot by the depth ratio), and phi by moments from control cells: phi = (var - mean) / mean^2, floored at zero. Compute n for the genes you care about, not the median gene. For BH-controlled screens, Bonferroni is conservative; a common shortcut is alpha ≈ q * (expected fraction of true hits). For designs with covariates or guide-level random effects, simulate with your own model (glmGamPoi or DESeq2-style fits in R, or statsmodels GLMs in Python) instead.

## Limits
The formula is asymptotic: for very low counts (a few nonzero cells) the normal approximation and the Wald test are poor. It ignores guide efficiency (a guide with 60% knockdown dilutes the effect), escaping cells, cell-to-cell differences in depth and between-guide or between-batch variance, all of which raise the real requirement. Power for a whole-transcriptome response (an energy-distance test, for example) behaves differently from per-gene power.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
