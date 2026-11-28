# Methods Kit 007 — Estimating the ambient RNA profile and subtracting contamination

**Area:** preprocessing · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Free RNA from lysed cells is captured in every droplet, so a cell's counts include genes that belong to other cell types, which can look like co-expression or a new state. The profile of this ambient RNA can be measured from empty droplets; how much of each cell is contamination can be read from marker genes the cell cannot express. This item implements both estimates and a group-wise subtraction.

**Background:** Ambient RNA estimation from empty droplets and silent marker genes, as in SoupX, Young & Behjati, GigaScience 2020. This is a minimal NumPy implementation of that idea, not the published software; it uses a simpler thinning step to remove counts.

## Where it helps
Droplet scRNA-seq of tissues with abundant, highly expressed cell-type-specific genes (haemoglobin in embryonic blood, cardiac myosins in heart, neural markers), where contamination makes unrelated cells appear to express them. Remove it before looking for co-expression, doublets, or intermediate states in developmental data, and before using marker presence to label cells.

## How it works
Profile: sum the counts of barcodes called empty and normalise, `p_g = sum_e x_eg / sum_e n_e` (a small pseudo-count keeps rare genes from being exactly zero).

Contamination: if a gene is silent in a group of cells, all its counts there are ambient, with `E[x_cg] = rho n_c p_g`. The Poisson maximum-likelihood estimate pools over cells and genes: `rho = sum x / sum (n_c p_g)`. Using several marker sets, each silent in the other groups, gives one pooled estimate and a per-group check.

Subtraction: for each group and gene, the expected ambient total is `S = rho sum_c n_c p_g`; a fraction `f = min(1, S / sum_c x_cg)` of that group's counts is taken as ambient, and each count is thinned with a binomial of probability `1 - f`. Subtracting per cell and gene would fail because the expectation in one cell is usually well below one count.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/007-ambient-rna-profile-and-subtraction/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "007-ambient-rna-profile-and-subtraction",
      "seed": 7,
      "by_true_contamination": [
        {
          "true_rho": 0.0,
          "estimated_rho": 0.0,
          "profile_l1_error_vs_true_soup": 0.0303,
          "off_type_marker_counts_before": 0,
          "off_type_marker_counts_after": 0,
          "own_marker_counts_kept_fraction": 1.0
        },
        {
          "true_rho": 0.05,
          "estimated_rho": 0.0502,
          "profile_l1_error_vs_true_soup": 0.0321,
          "off_type_marker_counts_before": 48604,
          "off_type_marker_counts_after": 929,
          "own_marker_counts_kept_fraction": 0.9827
        },
        {
          "true_rho": 0.1,
          "estimated_rho": 0.1007,
          "profile_l1_error_vs_true_soup": 0.0294,
          "off_type_marker_counts_before": 97315,
          "off_type_marker_counts_after": 1492,
          "own_marker_counts_kept_fraction": 0.9639
        },
        {
          "true_rho": 0.2,
          "estimated_rho": 0.2005,
          "profile_l1_error_vs_true_soup": 0.0288,
          "off_type_marker_counts_before": 193810,
          "off_type_marker_counts_after": 2302,
          "own_marker_counts_kept_fraction": 0.9225
        }
      ]
    }

## Reading the result
With true contamination 0.05, 0.1 and 0.2 the estimated fractions are 0.0502, 0.1007 and 0.2005; at 0 the estimate is exactly 0. The profile from 3000 empty droplets has L1 error about 0.03 from the true soup. Counts of the other types' markers fall from 48604 to 929 (rho 0.05), 97315 to 1492 (0.1) and 193810 to 2302 (0.2). Subtraction also removes the ambient share of each cell's own markers: the retained own-marker fraction is 0.9827, 0.9639 and 0.9225, which matches the closed form `(1 - rho) / (1 - rho + rho / 3)` for three equal-size types (0.982, 0.964, 0.923), because the soup contains one third of each marker's own share.

## Use it in your own project
`ambient_profile(counts, empty_mask)`, `estimate_contamination(X, p_amb, absent_genes, absent_cells)` or `estimate_rho_by_group(X, p_amb, marker_sets, groups)`, and `subtract_ambient(X, p_amb, rho, labels)` with `labels` giving a cluster per cell. Counts are `(cells, genes)`; you need the raw matrix including empty barcodes. Choose marker genes that are really silent in the other groups: the last test shows that using expressed genes overestimates rho. In practice use SoupX, DecontX or CellBender, which also model per-cell rho.

## Limits
One contamination fraction for all cells; real data vary by droplet. The profile is taken as the empty droplets' average, assuming they contain no cells' debris of another kind. The simulation has genes that are exactly silent; real markers leak at low levels, which biases rho upward. Thinning by group assumes the cluster labels are correct.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
