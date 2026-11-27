# Toolkit 031 — DE gene-set overlap: ceiling, chance level and threshold flips

**Area:** Metric reimplementations and their behaviour · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

A DE gene set built with a hard effect threshold is unstable for genes whose true effect sits near the threshold. This item measures the overlap (Jaccard, F1, precision, recall) between a truth set and the sets a perfect model, an inflating model, a shrinking model and a random guess would produce, and shows which genes flip.

This is an illustrative reimplementation; check veckit (github.com/aristoteleo/veckit) for the official definition. Only the effect threshold is used here; the tool's header notes that the official DE call may also require a statistical test.

## Why it matters for the next edition
For the perturbation task, set overlap with the truth DE list is an easy metric to explain, and an easy one to over-read. Two things matter for scale: even a perfect model does not score 1 because the truth set itself is noisy, and the random-guess baseline is not 0. A score should be read against both.

## What the tool does
`de_set(delta_hat, thr=0.25)` returns genes with `|delta| >= thr`. `overlap(pred, truth)` gives Jaccard `|A n B| / |A u B|`, F1 `2|A n B| / (|A| + |B|)` (so `F1 = 2J/(1+J)`), precision and recall. The chance Jaccard for a random set of size a against a fixed set of size b among g genes is `e / (a + b - e)` with `e = ab/g`. The truth has 500 genes, 80 with a true effect in 0.05 to 1.0. Each draw re-estimates the truth set with noise (SE 0.08), then builds the prediction sets independently; results are averaged over 100 draws. A second experiment counts how often each gene falls in the estimated set over 200 draws.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/031-de-set-overlap/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "031-de-set-overlap",
      "seed": 7,
      "estimation_se": 0.08,
      "threshold": 0.25,
      "mean_overlap_vs_truth_set_over_draws": {
        "perfect_model_replicate": {
          "jaccard": 0.8923,
          "f1": 0.9428,
          "precision": 0.9449,
          "recall": 0.9418,
          "size_pred": 66.58,
          "size_truth": 66.82
        },
        "effects_inflated_x1.3": {
          "jaccard": 0.8914,
          "f1": 0.9423,
          "precision": 0.9163,
          "recall": 0.9707,
          "size_pred": 70.78,
          "size_truth": 66.82
        },
        "effects_shrunk_x0.7": {
          "jaccard": 0.8063,
          "f1": 0.8922,
          "precision": 0.9626,
          "recall": 0.8324,
          "size_pred": 57.74,
          "size_truth": 66.82
        },
        "random_same_size": {
          "jaccard": 0.0736,
          "f1": 0.1362,
          "precision": 0.1362,
          "recall": 0.1362,
          "size_pred": 66.82,
          "size_truth": 66.82
        }
      },
      "chance_jaccard_same_size": 0.0707,
      "threshold_flips": {
        "genes_with_0.1<P(in set)<0.9": 12,
        "of_which_true_effect_within_0.1_of_threshold": 12
      },
      "note": "illustrative reimplementation; check veckit for the official definition"
    }

## Reading the result
- A perfect model's independent replicate has Jaccard 0.8923 (F1 0.9428) against the truth set: that is the ceiling at this noise level. Sets have about 67 genes.
- Random sets of the same size reach 0.0736 Jaccard, close to the analytic chance value of 0.0707. F1, precision and recall of a random set are all 0.1362 (about the set's share of the 500 genes).
- Inflating effects by 1.3 leaves Jaccard at 0.8914 but changes the mix: recall rises to 0.9707 and precision falls to 0.9163. Shrinking by 0.7 gives Jaccard 0.8063, precision 0.9626, recall 0.8324.
- 12 genes have a probability of being in the set between 0.1 and 0.9, and all 12 have a true effect within 0.1 of the threshold. The unstable part of the set is the near-threshold part.

## Use it on your own predictions
    from tool import de_set, overlap, chance_jaccard
    o = overlap(de_set(delta_pred, 0.25), de_set(delta_true, 0.25))   # arrays over genes; returns a dict
    base = chance_jaccard(len(pred_set), len(truth_set), n_genes)

Estimate your ceiling by building the set from two halves of the truth cells and comparing them. Report overlap relative to ceiling and chance, not as a raw number.

## Limits
- Only a threshold on the effect; no hypothesis test and no multiple-testing correction, which change the set and its stability.
- Gaussian noise with one SE for all genes.
- The truth set itself is a noisy estimate of the "true" set; the ceiling comes from that noise only.
- The prediction sets are made independently of the truth draw, which is optimistic for a model fitted to the same data.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
