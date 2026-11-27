# Toolkit 143 — Benjamini–Hochberg, Holm, Bonferroni and Benjamini–Yekutieli: what each one controls

**Area:** Statistics and experimental design · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

People say "multiple-testing corrected" as if it named one procedure. BH controls the expected fraction of false calls among the calls (FDR). Holm and Bonferroni control the chance of any false call (FWER). Benjamini–Yekutieli (BY) is BH made valid under arbitrary dependence, at a large cost in power. This item implements all four from scratch and measures FDR, FWER and power on a simulated 1000-gene panel with independent and equicorrelated test statistics.

## Why it matters for the next edition
The challenge's DE metrics use Benjamini–Hochberg. When you build a local DE scorer, tune a threshold or reason about how many genes "should" be called, you need to know that a BH call set is allowed to contain false genes (about 5% of calls at q = 0.05 in expectation) and that the chance of at least one false gene is high. Swapping in Holm or Bonferroni in a local check would shrink the call set by a factor of three or more and change which predictions look best.

## What the tool does
For sorted p-values `p_(1) <= ... <= p_(m)`:

    BH:   q_(i) = min_{j >= i} p_(j) * m / j
    Holm: q_(i) = max_{j <= i} (m - j + 1) * p_(j)
    Bonferroni: q = min(1, m p)
    BY:   q = min(1, BH q * sum_{i=1..m} 1/i)

`bh_reject_count(p, q)` gives the textbook step-up count (largest k with `p_(k) <= k q / m`), which equals the number of BH adjusted p-values at or below q. `simulate` draws z scores `z_g = effect * 1[g < m1] + sqrt(rho) * common + sqrt(1-rho) * e_g`, with 100 true effects of size 3 among 1000 genes, converts to two-sided normal p-values and records the false discovery proportion, whether any false call occurred and the fraction of true effects found, averaged over 200 panels.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/143-bh-step-up/tool.py --seed 7

## Reference output (seed 7)
    {
      "setting": {
        "genes": 1000,
        "true_de": 100,
        "effect_z": 3.0,
        "alpha": 0.05,
        "reps": 200,
        "fdr_bound_bh": 0.045
      },
      "independent": {
        "unadjusted_p<0.05": {
          "fdr": 0.3456,
          "fwer": 1.0,
          "power": 0.8543
        },
        "bonferroni": {
          "fdr": 0.0012,
          "fwer": 0.02,
          "power": 0.1454
        },
        "holm": {
          "fdr": 0.0012,
          "fwer": 0.02,
          "power": 0.1461
        },
        "bh": {
          "fdr": 0.0448,
          "fwer": 0.88,
          "power": 0.4987
        },
        "by": {
          "fdr": 0.0048,
          "fwer": 0.095,
          "power": 0.2141
        }
      },
      "equicorrelated_rho_0.5": {
        "unadjusted_p<0.05": {
          "fdr": 0.2469,
          "fwer": 1.0,
          "power": 0.8577
        },
        "bonferroni": {
          "fdr": 0.005,
          "fwer": 0.005,
          "power": 0.1497
        },
        "holm": {
          "fdr": 0.005,
          "fwer": 0.005,
          "power": 0.1511
        },
        "bh": {
          "fdr": 0.0206,
          "fwer": 0.23,
          "power": 0.4807
        },
        "by": {
          "fdr": 0.0007,
          "fwer": 0.045,
          "power": 0.247
        }
      },
      "toy_example": {
        "p": [
          0.001,
          0.008,
          0.039,
          0.041,
          0.042,
          0.06,
          0.074,
          0.205
        ],
        "bh_q": [
          0.008,
          0.032,
          0.0672,
          0.0672,
          0.0672,
          0.08,
          0.0846,
          0.205
        ],
        "holm": [
          0.008,
          0.056,
          0.234,
          0.234,
          0.234,
          0.234,
          0.234,
          0.234
        ]
      }
    }

## Reading the result
- Independent tests: BH's FDR is 0.0448, right at its theoretical value `alpha * m0 / m = 0.05 * 900 / 1000 = 0.045` (`fdr_bound_bh`). BH finds 49.9% of the true effects; Holm and Bonferroni find 14.6%. That is the price of controlling FWER (0.02) instead of FDR.
- BH's FWER is 0.88: in 88% of panels at least one false gene was called. This is expected and is not a violation; BH does not promise otherwise.
- Raw p < 0.05 has FDR 0.3456, so about a third of calls are false even with 85% power.
- BY is valid under any dependence and pays for it: FDR 0.0048 and power 0.2141, well below BH.
- With shared noise (rho 0.5) BH's FDR is 0.0206, lower than under independence, but its FWER is 0.23, not 0.88. False calls now come in bursts: most panels have none, a few have many, and the average fraction stays below the bound. Positive equicorrelation satisfies the positive-dependence condition under which BH is valid; this is not evidence that BH is safe under any dependence.
- Toy example: with eight p-values from 0.001 to 0.205, the BH q-values for the third to fifth are all 0.0672 (the step-up takes the minimum over later ranks), so at q < 0.05 BH calls two genes and Holm calls one.

## Use it on your own predictions
    from tool import bh_adjust, holm_adjust, by_adjust, bh_reject_count
    q = bh_adjust(p)            # p: 1-D array of per-gene p-values
    called = q < 0.05
Pass the p-values from your own per-gene test (see item 141 for the rank test). The adjusted values depend on the number of tests `m`, so adjust over the same gene panel the scorer uses, not a subset.

## Limits
- FDR and FWER here are Monte Carlo means over 200 panels; the independent BH FDR of 0.0448 has a standard error of a few thousandths.
- The correlated case is one equicorrelation structure (a single shared component). Real gene-gene correlation is block-structured and can be negative.
- BH controls the FDR on average. It says nothing about a particular call set, and nothing about the effect-size threshold added by the challenge's rule.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
