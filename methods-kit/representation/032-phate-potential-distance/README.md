# Methods Kit 032 — Potential-distance embedding of a branching process (PHATE-style)

**Area:** Representation · **Kind:** build · **Runtime:** < 1 s · **Dependencies:** NumPy

Build a diffusion representation from local distances, transform transition probabilities into potentials, and embed the resulting distances. Synthetic chain and branching examples show how diffusion time changes the geometry.

**Background** PHATE follows Moon et al., Nature Biotechnology (2019). This teaching version uses a dense adaptive kernel and metric scaling.

## Where it helps

Explore developmental data where continuous progressions and branches matter. Use distance comparisons and time sensitivity to inspect apparent branches without treating a 2D drawing as evidence of lineage direction.

## How it works

Construct a symmetrized adaptive kernel and normalize its rows to a Markov operator P. At diffusion time t, transform transition probabilities in Pᵗ to −log(Pᵗ+ε). Their row distances are then embedded by classical scaling and refined by stress majorization. A spectral-entropy knee selects the default time.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/032-phate-potential-distance/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "032-phate-potential-distance",
      "seed": 7,
      "1_chain_80_cells_from_middle_cell": {
        "t_5": {
          "separations": [
            5,
            10,
            15,
            20,
            30
          ],
          "diffusion_distance": [
            0.288,
            0.405,
            0.422,
            0.422,
            0.419
          ],
          "potential_distance": [
            25.42,
            46.68,
            63.1,
            74.58,
            82.5
          ],
          "ratio_sep30_over_sep10_diffusion": 1.036,
          "ratio_sep30_over_sep10_potential": 1.767,
          "pearson_with_separation_potential_without_floor": 0.9994
        },
        "t_20": {
          "separations": [
            5,
            10,
            15,
            20,
            30
          ],
          "diffusion_distance": [
            0.114,
            0.204,
            0.26,
            0.286,
            0.305
          ],
          "potential_distance": [
            17.87,
            34.64,
            48.91,
            60.47,
            76.04
          ],
          "ratio_sep30_over_sep10_diffusion": 1.5,
          "ratio_sep30_over_sep10_potential": 2.195,
          "pearson_with_separation_potential_without_floor": 0.9993
        }
      },
      "2_tree": {
        "data": "root branch splitting into two daughters, 100 cells each, 50 genes, noise sd 1",
        "von_neumann_entropy": {
          "t_1": 5.296,
          "t_5": 2.138,
          "t_20": 0.783,
          "t_60": 0.078,
          "knee_t": 9
        },
        "distance_vs_true_tree_distance": {
          "euclidean_genes": {
            "spearman_all_pairs": 0.793,
            "spearman_far_half_of_pairs": 0.574
          },
          "t_3": {
            "diffusion_spearman_all_pairs": 0.928,
            "potential_spearman_all_pairs": 0.883,
            "diffusion_spearman_far_half": 0.808,
            "potential_spearman_far_half": 0.6
          },
          "t_9": {
            "diffusion_spearman_all_pairs": 0.925,
            "potential_spearman_all_pairs": 0.919,
            "diffusion_spearman_far_half": 0.812,
            "potential_spearman_far_half": 0.754
          },
          "t_36": {
            "diffusion_spearman_all_pairs": 0.883,
            "potential_spearman_all_pairs": 0.881,
            "diffusion_spearman_far_half": 0.639,
            "potential_spearman_far_half": 0.632
          }
        },
        "embeddings_2d": {
          "pca_2d": {
            "spearman_map_distance_vs_tree_distance": 0.884,
            "knn10_same_branch_fraction": 0.912
          },
          "phate_2d": {
            "spearman_map_distance_vs_tree_distance": 0.921,
            "knn10_same_branch_fraction": 0.916,
            "stress_classical_mds": 0.055,
            "stress_after_smacof": 0.039
          }
        }
      }
    }

</details>

## Reading the result

On a simple chain, potential distances distinguish separations after ordinary diffusion distances flatten. For the synthetic tree, the map agrees more closely with latent tree distances than the PCA map. The choice of diffusion time changes fidelity.

## Use it in your own project

Pass a normalized (cells, features) array into phate. Inspect its returned diffusion time and potential-distance matrix along with the coordinates. Use the phate package on larger datasets or for maintained nearest-neighbour machinery.

## Limits

The dense computation is quadratic in memory and involves dense eigendecomposition. Choice of kernel, graph density and diffusion time affect interpretation. Agreement with a synthetic tree does not establish direction in biological data.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
