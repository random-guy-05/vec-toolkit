# Toolkit 159 — Nested cross-validation: the CV score of the configuration you picked is optimistic

**Area:** Statistics and experimental design · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

If you try many configurations (feature sets, regularisation, hyperparameters, blend weights) and report the cross-validated error of the winner, that number is biased low. The winner was chosen partly because its folds happened to be easy. Nested cross-validation puts the whole selection procedure inside an outer loop, so the outer error estimates the error of "select, then refit". This item compares the two on a ridge regression problem where the true error can be measured on a large fresh sample.

## Why it matters for the next edition
Tuning a prediction method on a few held-out stages, specimens or crops and then quoting the best configuration's held-out score is the same selection effect. The more configurations tried and the fewer the held-out units, the larger the optimism. A participant can use nested CV, or a held-out unit never touched during selection, to see what the procedure is worth before spending a scored submission on it.

## What the tool does
`select(X, y, configs, folds)` returns the configuration with the lowest k-fold CV error and that error. `nested_cv_error(X, y, configs, rng, outer=5, inner=5)` runs the same selection inside each outer training set, refits the winner on that training set and scores it on the outer test fold. `ridge_fit` is ridge regression with an unpenalised intercept, solved in closed form.

The problem: 60 samples, 30 standard-normal features, two of which carry signal (coefficients 0.3 and 0.2), noise sd 1. The configurations are 60 random subsets of 5 features crossed with ridge penalties 0.1, 3 and 30 (180 in all). For each replicate, the true error of the selected model is measured on 5000 fresh samples. The irreducible MSE is 1.0 and predicting the mean gives `1 + 0.3^2 + 0.2^2 = 1.13`.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/159-nested-cross-validation/tool.py --seed 7

## Reference output (seed 7)
    {
      "setting": {
        "n": 60,
        "features": 30,
        "true_signal_coefs": [
          0.3,
          0.2
        ],
        "configs": "60 random 5-feature subsets x 3 ridge penalties",
        "outer_folds": 5,
        "inner_folds": 5,
        "replicates": 20
      },
      "reference_mse": {
        "irreducible_noise": 1.0,
        "predict_the_mean": 1.13
      },
      "mean_mse": {
        "selected_cv": 1.0263,
        "nested_cv": 1.2496,
        "true_test": 1.2019
      },
      "optimism_selected_cv": 0.1756,
      "bias_nested_cv": 0.0477,
      "fraction_reps_selected_cv_below_true": 0.85
    }

## Reading the result
Averages are over 20 replicates.
- The CV error of the selected configuration is 1.0263. That sits only 0.03 above the irreducible MSE of 1.0, a level only a model that has found the true signal could approach, yet the winner is chosen from random 5-feature subsets and mostly uses noise features. The true test error of that winner is 1.2019, worse than predicting the mean (1.13). The optimism is 0.1756.
- In 85% of replicates the selected CV error is below the true error.
- The nested CV error is 1.2496. It is 0.0477 above the true error: nested CV is not exactly unbiased, and here it errs on the pessimistic side, because each outer fold selects and trains on 80% of the data and the final model uses all of it. A slightly pessimistic estimate of the procedure is the less harmful direction.
- With 20 replicates, treat the third decimal of these means as noise; the pattern (large optimism, small nested bias) is what the tests check across seeds.

## Use it on your own predictions
    from tool import select, nested_cv_error, kfold_indices
    cfg, cv_err = select(X, y, configs, kfold_indices(len(y), 5, rng))        # optimistic
    nested = nested_cv_error(X, y, configs, rng, outer=5, inner=5)            # honest for the procedure
A configuration is `(feature_index_array, ridge_penalty)`. To use a different learner, replace `ridge_fit`, `mse` and `cv_error`. Folds here are random rows; when rows come from specimens, use folds that hold out whole specimens or stages.

## Limits
- Nested CV costs `outer` times more than plain CV, and each outer fold may pick a different configuration. It estimates the performance of the procedure, not of one configuration.
- Folds are random rows. With cells nested in specimens, random-row folds leak and understate error at every level.
- One problem is shown, with a deliberately large configuration space relative to the sample size. With few configurations or a lot of data the optimism is much smaller.
- Selection among configurations that depend on the whole dataset (feature scaling or filtering fitted before CV) leaks in a way nesting does not fix; keep that inside the loop too.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
