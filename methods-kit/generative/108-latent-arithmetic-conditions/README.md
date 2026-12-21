# Methods Kit 108 — Latent arithmetic for conditions, and when it fails (teach)

**Area:** generative · **Kind:** teach · **Runtime:** ~5 s · **Dependencies:** NumPy

Latent arithmetic predicts what a condition does to a cell by encoding a control cell, adding the average latent difference between treated and control cells, and decoding. It is simple and often a good first model, but it rests on one assumption: the effect is the same wherever the cell sits in the latent space. This item makes that assumption visible by testing it on two synthetic cases, one where it holds and one where the effect depends on cell type.

**Background:** Vector arithmetic in the latent space of generative models (for example Radford, Metz & Chintala, ICLR 2016), used for perturbation prediction in single-cell autoencoders such as scGen (Lotfollahi, Wolf & Theis, Nature Methods 2019). This is a minimal NumPy illustration of the idea, not scGen.

## Where it helps
- Predicting the response of a cell type that was not treated in the experiment from cell types that were.
- Quick baselines for perturbation screens and for condition changes across embryonic stages or genotypes.
- Teaching: the failure case tells you what to check before trusting any shift-based predictor.

## How it works
- Train an autoencoder (item 106) on every cell that is available. Here the held-out group is "type-1 cells under treatment", which the model never sees.
- Global delta: mean latent of treated type-0 cells minus mean latent of control type-0 cells.
- Prediction for type-1: decode(encode(control type-1 cells) + delta).
- Shared effect: treatment adds the same vector of gene changes in both types. Interaction: in type 1 the same genes move by the opposite amount.
- Baselines: no shift at all, and an oracle type-specific delta that uses the held-out treated type-1 cells (not available in practice; it shows that the latent space itself is fine).
- Score: mean squared error between the predicted and true mean expression profile of held-out treated type-1 cells, averaged over 3 runs.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/108-latent-arithmetic-conditions/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "108-latent-arithmetic-conditions",
      "seed": 7,
      "error_of_predicted_mean_profile_for_held_out_treated_type": {
        "shared_effect": {
          "no_shift_error": 0.4838,
          "latent_arithmetic_error": 0.1316,
          "oracle_type_specific_error": 0.1432
        },
        "cell_type_dependent_effect": {
          "no_shift_error": 0.4789,
          "latent_arithmetic_error": 1.5411,
          "oracle_type_specific_error": 0.1892
        }
      },
      "note": "mean squared error over genes of the predicted against the true mean profile; averaged over 3 runs"
    }

</details>

## Reading the result
Mean squared error of the predicted mean profile of held-out treated type-1 cells, averaged over three runs:

| case | no shift | latent arithmetic | type-specific oracle |
|---|---|---|---|
| shared effect | 0.484 | 0.132 | 0.143 |
| effect depends on cell type | 0.479 | 1.541 | 0.189 |

- With a shared effect, one global shift removes about three quarters of the error (0.484 to 0.132).
- With an interaction, the global shift moves the held-out type the wrong way and the error is 1.541, more than three times worse than doing nothing (0.479). The oracle with a type-specific shift gets 0.189, so the latent space itself is fine; the single shift is what fails.
- The oracle is not zero because the decoder never saw treated type-1 cells and extrapolates imperfectly; individual runs vary (the tests use ranges, not these exact values).

## Use it in your own project
Use any encoder and decoder (`AE.encode`, `AE.decode` here). The decisive check is the one in `evaluate`: hold out one cell type under treatment, predict it, and compare with no shift and with the type-specific delta. If the type-specific delta does much better than the global one in your data, a single shift is not enough; use shifts that depend on cell type or on latent position (for example a conditional decoder). For real data, scGen and its relatives use the same arithmetic in a VAE latent space.

## Limits
- Both cases are idealised: two cell types, one treatment, a clean additive-in-gene-space effect.
- Only the mean profile is scored; a model can get the mean right and the spread wrong.
- A nonlinear decoder can distort a latent shift, so even a shared effect is only approximately recovered.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
