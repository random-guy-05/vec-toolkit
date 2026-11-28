# Methods Kit 128 — Clustering perturbations into shared response programmes

**Area:** Perturbation modelling · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Perturbations that act through the same pathway produce similar downstream expression changes. Grouping perturbations by the similarity of their effect profiles recovers these shared programmes without annotation. This item does that end to end on effect vectors, including the filter that keeps inactive perturbations from forming noise clusters.

**Background:** hierarchical clustering of perturbation effect profiles by correlation, as used to group genes into functional modules in genome-scale and combinatorial Perturb-seq (Replogle et al., Cell 2022; Norman et al., Science 2019); average linkage is Sokal and Michener's UPGMA (1958). A minimal NumPy version, not their pipeline.

## Where it helps
Screens with hundreds to thousands of perturbations where you want to know which perturbed genes belong together, which perturbations have no effect, and which behave as opposite members of the same programme (activators and repressors of one pathway).

## How it works
The profile of each perturbation is a vector of effects over genes. The distance is 1 - r (signed) or 1 - |r| (sign-blind), with r the Pearson correlation between profiles. Average linkage merges the two clusters with the smallest mean pairwise distance until k clusters remain. The number of clusters is the k in 2..8 with the best mean silhouette. A perturbation is called active if its effect vector norm exceeds the noise-only norm, noise_sd * sqrt(genes), by z standard deviations of that norm (about noise_sd / sqrt(2)). The adjusted Rand index compares two partitions, is 1 for identical partitions regardless of labels and has mean 0 for random ones.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/128-perturbation-programme-clustering/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "128-perturbation-programme-clustering",
      "seed": 7,
      "main": {
        "perturbations": 55,
        "truly_inactive": 10,
        "flagged_inactive": 11,
        "inactive_flagged_correctly": 10,
        "k_by_silhouette": 3,
        "adjusted_rand_index": 1.0
      },
      "ari_by_strength": {
        "0.5": 0.372,
        "1.0": 0.973,
        "1.5": 1.0,
        "2.5": 1.0
      },
      "sign_flipped_members": {
        "k_signed_by_silhouette": 4,
        "k_sign_blind_by_silhouette": 3
      }
    }

## Reading the result
Of 55 simulated perturbations, 10 are inactive and the activity filter flags 11 as inactive, including all 10. The remaining 45 are clustered into the planted 3 programmes (chosen by silhouette) with ARI 1.0. When the programme signal is weakened, ARI falls: 0.372 at strength 0.5, 0.973 at 1.0 and 1.0 from 1.5 on. When half of one programme acts in the opposite direction, the signed distance gives 4 clusters (the sign-flipped members form their own), whereas the sign-blind distance gives 3.

## Use it in your own project
    from tool import correlation_distance, average_linkage, choose_k, active_mask
    act = active_mask(E, noise_sd)                # E: (perturbations, genes) effect matrix
    D = correlation_distance(E[act], use_abs=False)
    labels = average_linkage(D, choose_k(D))

Use effects that are already on a common scale and restricted to variable genes. Estimate noise_sd from non-targeting control groups. For thousands of perturbations switch to a library implementation (SciPy hierarchical clustering, or Leiden clustering on a neighbour graph).

## Limits
Hierarchical clustering assumes that each perturbation belongs to exactly one programme; perturbations acting in two pathways are placed in one of them. Silhouette tends to prefer few large clusters when programmes are nested. The noise standard deviation is taken as known and equal across genes, which is rarely true.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
