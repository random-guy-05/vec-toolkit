# Methods Kit 183 — Label shift: re-estimating class priors in a new dataset with EM

**Area:** generalization · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Estimate changes in cell-type proportions from classifier outputs on unlabelled cells. The example compares EM prior adjustment with a confusion-matrix estimate.

**Background:** Prior probability adjustment by EM, Saerens, Latinne & Decaestecker, Neural Computation 2002. Black-box shift estimation, Lipton, Wang & Smola, ICML 2018.

## Where it helps

Re-estimate the cell-type composition of a specimen when type frequencies differ from a labelled reference and within-type feature distributions remain comparable.

## How it works

Reweight each source classifier probability by the current target-to-source prior ratio, renormalise each cell and average the new probabilities. Iterate these EM steps. The alternative estimates target priors from the source validation confusion matrix and target predicted frequencies.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/183-label-shift-em-priors/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "183-label-shift-em-priors",
      "seed": 7,
      "source_prior": [
        0.25,
        0.25,
        0.25,
        0.25
      ],
      "true_new_prior": [
        0.55,
        0.25,
        0.15,
        0.05
      ],
      "estimated_prior_em": [
        0.5546,
        0.2331,
        0.1534,
        0.0589
      ],
      "estimated_prior_bbse": [
        0.5634,
        0.2238,
        0.1458,
        0.0669
      ],
      "naive_predicted_fractions": [
        0.4397,
        0.256,
        0.1963,
        0.108
      ],
      "max_abs_error_em": 0.0169,
      "max_abs_error_naive": 0.1103,
      "em_iterations": 57,
      "loglik_monotone": true,
      "accuracy_source_posteriors": 0.701,
      "accuracy_after_prior_adjustment": 0.7522
    }

</details>

## Reading the result

EM recovers the four planted proportions more closely than raw predicted frequencies. Adjusting the posteriors also improves classification accuracy in this simulation.

## Use it in your own project

Call `em_priors(P, source_prior)` with an (n_target, k) posterior matrix and a length-k positive prior vector using identical class order. Use held-out reference cells to assess probability quality or compare with `bbse_priors`. The Python package abstention includes related label-shift adjustments.

## Limits

The method assumes all target types occur in the source and their class-conditional feature distributions remain stable. Similar types can make confusion-matrix inversion unreliable.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
