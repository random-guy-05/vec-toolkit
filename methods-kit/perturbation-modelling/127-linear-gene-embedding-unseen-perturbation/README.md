# Methods Kit 127 — Linear models on gene embeddings for unseen perturbations

**Area:** Perturbation modelling · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A perturbation that was not measured can still be predicted if it can be described by features and if effects share low-dimensional structure across genes. This item implements the simple linear version: embed genes by the leading singular vectors of the training effects, then regress the perturbation coordinates on the perturbation features.

**Background:** the linear low-rank baseline model for unseen perturbations discussed in Ahlmann-Eltze, Huber and Anders (2024-2025), a benchmark of deep-learning perturbation predictors against simple linear models. This is a minimal NumPy version, not their code.

## Where it helps
Predicting knockdown effects of genes absent from a screen, from features such as embeddings of the perturbed gene, pathway membership or co-expression. It is the baseline any learned perturbation predictor has to beat on held-out perturbations.

## How it works
With b the mean training effect, the centred training effects are decomposed by SVD and G is the matrix of the first k left singular vectors. Each training perturbation's coordinates in the gene embedding are T = G^T (E - b). Centred features F are regressed on T by ridge regression, W^T = (F^T F + lambda I)^-1 F^T T. A new perturbation with features f is predicted as b + G W (f - f_mean). If features and effects share a rank-k structure, the prediction is exact without noise.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/127-linear-gene-embedding-unseen-perturbation/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "127-linear-gene-embedding-unseen-perturbation",
      "seed": 7,
      "setting": "100 genes, 90 training and 30 unseen perturbations, rank 5, 8 features, 10 repeats each",
      "results": [
        {
          "feature_noise_sd": 0.0,
          "squared_error_over_pooled_mean_baseline": 0.02
        },
        {
          "feature_noise_sd": 0.3,
          "squared_error_over_pooled_mean_baseline": 0.056
        },
        {
          "feature_noise_sd": 1.0,
          "squared_error_over_pooled_mean_baseline": 0.279
        },
        {
          "feature_noise_sd": 3.0,
          "squared_error_over_pooled_mean_baseline": 0.71
        },
        {
          "feature_noise_sd": 100.0,
          "squared_error_over_pooled_mean_baseline": 1.125
        }
      ]
    }

## Reading the result
On the synthetic data (100 genes, 90 training and 30 unseen perturbations, rank 5, 8 features), the squared error relative to the pooled-mean baseline is 0.02 with noiseless features, 0.056 at feature noise 0.3, 0.279 at 1.0 and 0.71 at 3.0. With uninformative features (noise 100) the ratio is 1.125, worse than predicting the mean, which is the price of fitting a model on features that carry nothing.

## Use it in your own project
    from tool import fit, predict, mean_baseline
    model = fit(E_train, F_train, k=10, ridge=1.0)   # E_train: (genes, n_train); F_train: (n_train, d)
    E_hat = predict(model, F_new)                    # (genes, n_new)

Choose k and ridge by cross-validation over perturbations (hold out whole perturbations, not cells). Always compare with `mean_baseline` on the same held-out perturbations. For a very large number of genes use a truncated SVD (randomised SVD) instead of the full one.

## Limits
A linear map cannot represent saturation, interactions or effects that only exist in some contexts. The gene embedding is learned from training perturbations only, so effects in directions not seen in training cannot be predicted. Features must be defined independently of the held-out perturbation's measured effects, otherwise the held-out error is optimistic.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
