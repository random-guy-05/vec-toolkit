# Methods Kit 146 — Scoring an inferred network against ground truth: AUPR and the random baseline

**Area:** Gene regulatory networks · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

Gene networks are sparse, so how a network inference method is summarised matters as much as the method. This item implements precision-recall curves with correct tie handling, average precision, AUROC and the exact expected average precision of a random ranking, and shows how these behave as the true edge density changes.

**Background:** Precision-recall evaluation of network inference follows common practice in benchmark studies of network inference (for example Marbach et al., Nature Methods 2012) and the interpolation caveats of Davis & Goadrich, ICML 2006. The exact random-ranking expectation is given under How it works; this is a plain NumPy implementation.

## Where it helps
- Comparing two network-inference methods on a simulated or curated reference network, and saying how far above chance each one is.
- Choosing what counts as a pair: directed or undirected, with or without self-edges, and which genes are eligible (for example only TF to target).
- Any sparse detection task in a developmental project (for example calling ligand-receptor pairs or marker genes) where AUROC looks high but few calls are right.

## How it works
Sort pairs by score. At each distinct score value, take all tied pairs together, then precision = TP / selected and recall = TP / all true. Average precision is AP = sum_k (R_k - R_{k-1}) P_k. AUROC is the rank statistic. For a uniformly random ranking of N pairs with P true, the exact expected AP is E[AP] = (1/N) [H_N + (P - 1)/(N - 1) (N - H_N)], where H_N is the N-th harmonic number. For large N this is close to P/N, the edge density, plus a small ln(N)/N term. A method that gives every pair the same score has AP = P/N exactly because all pairs enter at once. Quote AP together with the density and the baseline, or the ratio to it.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/146-aupr-network-evaluation-random-baseline/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "146-aupr-network-evaluation-random-baseline",
      "seed": 7,
      "n_genes": 100,
      "method_quality_shift_in_noise_sd": 2.0,
      "by_density": {
        "density=0.005": {
          "pairs": 9900,
          "true_edges": 41,
          "auroc": 0.9474,
          "average_precision": 0.2595,
          "aupr_trapezoid": 0.2528,
          "random_baseline_ap": 0.005,
          "ap_over_baseline": 51.64
        },
        "density=0.020": {
          "pairs": 9900,
          "true_edges": 195,
          "auroc": 0.9335,
          "average_precision": 0.4133,
          "aupr_trapezoid": 0.412,
          "random_baseline_ap": 0.0206,
          "ap_over_baseline": 20.09
        },
        "density=0.100": {
          "pairs": 9900,
          "true_edges": 993,
          "auroc": 0.9269,
          "average_precision": 0.679,
          "aupr_trapezoid": 0.6788,
          "random_baseline_ap": 0.1011,
          "ap_over_baseline": 6.72
        },
        "density=0.300": {
          "pairs": 9900,
          "true_edges": 2990,
          "auroc": 0.9212,
          "average_precision": 0.8502,
          "aupr_trapezoid": 0.8502,
          "random_baseline_ap": 0.3026,
          "ap_over_baseline": 2.81
        }
      },
      "random_ranking_check_density_0.02": {
        "mean_ap_of_200_shuffles": 0.0231,
        "closed_form_expected_ap": 0.023,
        "edge_density": 0.0221,
        "ap_when_all_scores_are_tied": 0.0221
      }
    }

## Reading the result
Every simulated method has the same quality (true edges score 2 noise standard deviations higher), on 100 genes and 9,900 directed pairs. AUROC stays between 0.9212 and 0.9474 across densities from 0.5 to 30 percent. Average precision does not: 0.2595 at 41 true edges, 0.4133 at 195, 0.679 at 993 and 0.8502 at 2,990. The random baseline is the density (0.005, 0.0206, 0.1011, 0.3026), so the AP-over-baseline ratio is 51.64, 20.09, 6.72 and 2.81. The same method looks weak or strong depending on how sparse the truth is, unless the baseline is shown. The trapezoid area is within 0.01 of AP in these runs.

The last block checks the baseline: the mean AP of 200 random shuffles is 0.0231 against the closed form 0.023 and the density 0.0221, and a constant score gives exactly the density, 0.0221.

## Use it in your own project
`edge_vectors(score, truth, directed)` turns two (genes, genes) matrices into the flat vectors that count; `average_precision(scores, labels)`, `auroc(scores, labels)`, `precision_recall_curve(...)` and `expected_ap_random(n_pairs, n_pos)` do the rest. Decide the pair set before you compute anything and report it. For standard evaluations on benchmark networks, library implementations (scikit-learn's `average_precision_score`) agree with this one on untied scores.

## Limits
- One number hides the shape of the curve: also report precision at a fixed number of top edges, which is what a lab validating candidates will use.
- The reference network is itself incomplete, so "false positives" may be unvalidated true edges.
- The baseline here assumes every pair is equally likely to be an edge; if candidate regulators are restricted, restrict the pair set instead.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
