# Methods Kit 043 — Choosing a clustering resolution by subsample stability

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

Repeated cell subsampling measures how sensitive a graph partition is to imperfect sampling. The example compares candidate resolutions on planted groups and a single smooth population.

**Background:** Subsampling for clustering stability, Ben-Hur, Elisseeff & Guyon, Pacific Symposium on Biocomputing 2002. This example implements the core ideas in NumPy.

## Where it helps

Compare candidate resolutions when subpopulation names must replicate across an atlas or repeated sampling runs.

## How it works

Subsample rows, rebuild each kNN graph, and cluster across resolutions. Compare labels only on cells present in both draws using the adjusted Rand index. Select a stable resolution with multiple groups.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/043-resolution-by-subsample-stability/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "043-resolution-by-subsample-stability",
      "seed": 7,
      "four_planted_states": {
        "by_resolution": {
          "0.05": {
            "stability_ARI": 1.0,
            "mean_n_clusters": 3.0
          },
          "0.2": {
            "stability_ARI": 0.995,
            "mean_n_clusters": 4.0
          },
          "0.5": {
            "stability_ARI": 1.0,
            "mean_n_clusters": 4.0
          },
          "1": {
            "stability_ARI": 1.0,
            "mean_n_clusters": 4.0
          },
          "2": {
            "stability_ARI": 0.99,
            "mean_n_clusters": 4.0
          },
          "4": {
            "stability_ARI": 0.48,
            "mean_n_clusters": 17.0
          },
          "8": {
            "stability_ARI": 0.435,
            "mean_n_clusters": 46.67
          }
        },
        "chosen_resolution": 2.0,
        "clusters_at_choice": 4.0
      },
      "single_population_no_structure": {
        "by_resolution": {
          "0.05": {
            "stability_ARI": 1.0,
            "mean_n_clusters": 1.0
          },
          "0.2": {
            "stability_ARI": 1.0,
            "mean_n_clusters": 1.0
          },
          "0.5": {
            "stability_ARI": 1.0,
            "mean_n_clusters": 1.0
          },
          "1": {
            "stability_ARI": 0.316,
            "mean_n_clusters": 7.17
          },
          "2": {
            "stability_ARI": 0.354,
            "mean_n_clusters": 14.67
          },
          "4": {
            "stability_ARI": 0.365,
            "mean_n_clusters": 28.67
          },
          "8": {
            "stability_ARI": 0.351,
            "mean_n_clusters": 59.0
          }
        },
        "chosen_resolution_with_2plus_clusters": null
      }
    }

</details>

## Reading the result

The selected resolution gives four groups in the mixture. A unitary population can be very stable as one group, but never clears the multiple-group criterion in this run.

## Use it in your own project

Use `stability_curve(X, gammas, k_nn=12, n_runs=6, frac=0.8, seed=0)` with cells by embedding features. For large datasets implement the same resampling protocol on sparse Scanpy graphs.

## Limits

A stable partition can be coarse or reflect technical effects. Resample by specimen when specimen-to-specimen reproducibility matters.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
