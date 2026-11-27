# Toolkit 131 — Transfer a mosaic knockout as a mixture of responders, not as a mean shift

**Area:** baselines · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Conditional knockouts are often mosaic: only a fraction rho of cells recombine and lose the gene. The usual effect estimate, KO mean minus control mean, equals `rho x delta`. Adding it to every target cell gives the right pseudobulk but moves every cell partway, so the result is full of "half-knocked-out" cells that exist in neither population. This item estimates rho and the full per-type effect from the training KO and transfers the KO as a mixture.

## Why it matters for the next edition
Perturbation tasks score predicted cell populations with distribution-level and DE-style metrics, not only with means. When the training KO is mosaic, a mean-shift transfer can match pseudobulk DE well and still be wrong cell by cell. The KO gene's own expression usually shows the mosaicism directly, because it is bimodal in the KO sample.

## What the tool does
Simulation: `devsim.py` control cells. Each cell is a responder with probability rho and then gets the full devsim KO effect `delta_k(t)`; other cells are unchanged. The KO composition shift is left out here.

Estimation (`estimate_mosaic`), on the KO gene's residual `r = x_j - mean_control_k,j`:
- two-component EM with known component 0 `N(0, s0^2)` (s0 from control residuals) and free component 1 `N(m1, s0^2)`: `rho_hat` = mixing weight;
- responders (posterior above 0.5) give the full effect `delta_hat_k = mean(responders in k) - mean(control in k)`.

Transfers to the target stage's control cells:
- **mean shift:** `x + (mean KO_k - mean ctrl_k)`, which is about `x + rho delta_k` for every cell;
- **mixture:** `x + delta_hat_k` for a random `rho_hat` fraction of cells.

Both have the same expected mean. Distribution diagnostics: energy distance (V-statistic, illustrative) on all genes and on KO-affected genes, and the fraction of cells whose KO-gene residual lies between 25% and 75% of the full self effect ("halfway" cells). A rho = 1 run checks that the two transfers coincide when there is no mosaicism.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/131-mosaic-ko-transfer/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "131-mosaic-ko-transfer",
      "seed": 7,
      "ko_gene": 7,
      "t_train": 2.0,
      "t_target": 3.0,
      "mosaic": {
        "rho_true": 0.6,
        "rho_hat": 0.6,
        "n_affected_genes": 12,
        "truth_halfway_cell_fraction": 0.039,
        "predictions": {
          "no_effect": {
            "pseudobulk_rmse": 0.4362,
            "energy_all_genes": 1.0542,
            "energy_affected_genes": 1.4555,
            "halfway_cell_fraction": 0.049
          },
          "mean_shift": {
            "pseudobulk_rmse": 0.0398,
            "energy_all_genes": 0.1332,
            "energy_affected_genes": 0.2427,
            "halfway_cell_fraction": 0.829
          },
          "mixture": {
            "pseudobulk_rmse": 0.0373,
            "energy_all_genes": 0.0232,
            "energy_affected_genes": 0.0133,
            "halfway_cell_fraction": 0.07
          },
          "oracle_resample": {
            "pseudobulk_rmse": 0.0201,
            "energy_all_genes": 0.0186,
            "energy_affected_genes": 0.0095,
            "halfway_cell_fraction": 0.049
          }
        }
      },
      "complete_ko_rho_1": {
        "rho_true": 1.0,
        "rho_hat": 1.0,
        "n_affected_genes": 12,
        "truth_halfway_cell_fraction": 0.063,
        "predictions": {
          "no_effect": {
            "pseudobulk_rmse": 0.719,
            "energy_all_genes": 2.8884,
            "energy_affected_genes": 3.9119,
            "halfway_cell_fraction": 0.064
          },
          "mean_shift": {
            "pseudobulk_rmse": 0.0389,
            "energy_all_genes": 0.0323,
            "energy_affected_genes": 0.0285,
            "halfway_cell_fraction": 0.06
          },
          "mixture": {
            "pseudobulk_rmse": 0.0389,
            "energy_all_genes": 0.0258,
            "energy_affected_genes": 0.0324,
            "halfway_cell_fraction": 0.06
          },
          "oracle_resample": {
            "pseudobulk_rmse": 0.0262,
            "energy_all_genes": 0.0266,
            "energy_affected_genes": 0.0137,
            "halfway_cell_fraction": 0.049
          }
        }
      }
    }

## Reading the result
- `rho_hat` recovers rho = 0.6. The self effect (-3) is about 6-7 within-type standard deviations, so the two components separate cleanly.
- The pseudobulk error is the same for mean shift and mixture (about 0.04). A pseudobulk check cannot tell them apart.
- On affected genes the mean shift's energy distance is about 18x the mixture's, which is close to the oracle resample. About 83% of mean-shifted cells are "halfway" cells; the truth has about 4%.
- With rho = 1 the two transfers give the same distribution, so the mixture costs nothing when the KO is complete.

## Use it on your own predictions
    from tool import estimate_mosaic, mean_shift_effect, mixture_transfer
    rho_hat, post, delta_full = estimate_mosaic((ctrl_L, ctrl_X), (ko_L, ko_X), ko_gene, K)
    labels, X = mixture_transfer((tgt_L, tgt_X), delta_full, rho_hat, rng)
This needs the KO gene to be measured and its loss to be large relative to within-type noise. For a floxed exon that is not in the gene panel, use another marker of recombination such as a reporter gene.

## Limits
- It assumes rho is the same at the training and target stages and in every cell type. Recombination efficiency often differs by lineage and over time.
- The EM fixes the non-responder component at the control distribution with equal variance. With a weak self effect or high dropout, rho_hat becomes unreliable.
- It ignores the KO's composition shift and any non-cell-autonomous effects on non-responders.
- The energy distance is a stand-in, not an official metric.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
