# Toolkit 188 — Cre/loxP conditional knockouts: who is actually knocked out

**Area:** onboarding · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

A conditional knockout deletes a gene only in chosen cells. The gene is "floxed" (flanked by loxP sites), and a Cre recombinase expressed from a lineage-specific driver cuts out the flanked DNA. Recombination is not perfect: not every Cre-expressing cell recombines both alleles, recombination happens at different times, and protein made before the cut lingers (perdurance). This toy simulation shows how those facts dilute the effect you measure.

## Why it matters for the next edition
Perturbation tasks compare knockout embryos with controls. The measured response is a population average over cells that are fully deleted, partly deleted, not deleted, or outside the Cre lineage altogether. A prediction built for an ideal "null cell" will overshoot. Recombination reporters help find the lineage, but a reporter-positive cell is not proof that the target gene was deleted in that cell.

## What the tool does
A fraction `f` of cells is in the Cre lineage. In each lineage cell each of two floxed alleles is excised independently with probability `p`; a reporter recombines independently with probability `p_reporter`. Excision times are uniform over the last `T` days, and protein from an excised allele decays with half-life `h`. A downstream gene responds linearly to the remaining protein, keeping 10% basal expression. Closed forms the simulation is checked against:

    fraction homozygous deleted = f p^2,   heterozygous = 2 f p (1 - p)
    mean protein = 1 - f p (1 - D),        D = (h / (T ln 2)) (1 - exp(-T ln 2 / h))
    P(homozygous | reporter+) = p^2

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/188-cre-flox-knockout-concepts/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "parameters_toy": {
        "n_cells": 20000,
        "f_lineage": 0.3,
        "p_allele": 0.8,
        "p_reporter": 0.9,
        "window_days": 1.0,
        "half_life_days": 0.25,
        "response_gain": 0.9
      },
      "expected_closed_form": {
        "homozygous_deleted": 0.192,
        "heterozygous": 0.096,
        "mean_protein": 0.8412,
        "mean_decay_factor_D": 0.3381,
        "P_homozygous_given_reporter": 0.64
      },
      "simulated": {
        "fraction_homozygous_deleted": 0.192,
        "fraction_heterozygous": 0.095,
        "mean_protein_whole_sample": 0.8407,
        "P_homozygous_given_reporter_positive": 0.6391,
        "downstream_log2FC_vs_wildtype": {
          "whole_sample": -0.2233,
          "cre_lineage_only": -0.9369,
          "homozygous_deleted_only": -1.3128
        }
      },
      "simulated_without_perdurance": {
        "whole_sample": -0.3503,
        "cre_lineage_only": -1.8261,
        "homozygous_deleted_only": -3.3219
      }
    }

## Reading the result
- With f = 0.3 and p = 0.8, only 0.192 of all cells are homozygous deleted (closed form 0.192), and 0.095 are heterozygous.
- Among reporter-positive cells, only 0.6391 are homozygous deleted (closed form 0.64).
- Mean protein in the whole sample is 0.8407 (closed form 0.8412). Because of perdurance, an excised allele still has on average a third of its protein (D = 0.3381).
- The downstream log2 fold change depends on who you average over: −0.2233 for the whole sample, −0.9369 within the Cre lineage, −1.3128 in homozygous deleted cells only.
- Without perdurance the same three numbers are −0.3503, −1.8261 and −3.3219 (the last is log2 of the 10% basal level). Timing matters as much as genotype.

## Use it on your own predictions
    from tool import expected, simulate, summarise, PARAMS
    expected(dict(PARAMS, f_lineage=0.15, p_allele=0.9))
Before predicting a knockout, estimate which fraction of the sampled cells is in the Cre lineage and how complete recombination is likely to be, then scale the response you predict to that mixture.

## Limits
- Alleles and the reporter recombine independently here; in real cells they are correlated but not identical.
- Linear response, uniform excision times, a fixed lineage fraction. No compensation, cell death, selection against deleted cells, or changes in composition.
- All parameters are invented.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
