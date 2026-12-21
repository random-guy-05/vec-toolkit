# Methods Kit 109 — A small affine-coupling normalising flow

**Area:** generative · **Kind:** build · **Runtime:** ~5 s · **Dependencies:** NumPy

A normalising flow is a generative model with an exact likelihood and exact sampling. This item builds the standard affine-coupling flow from scratch: layers that leave half of the coordinates alone and scale and shift the other half using a small neural net, stacked with alternating halves. Backprop through the log-determinant and through the coupling is written by hand and checked numerically.

**Background:** Normalising flows with affine coupling layers: NICE (Dinh, Krueger & Bengio, 2014, arXiv) and RealNVP (Dinh, Sohl-Dickstein & Bengio, ICLR 2017). This is a minimal NumPy implementation of the idea, with a bounded scale and no batch-norm layers.

## Where it helps
- Density estimation in a low-dimensional latent space of cells (for example a few PCs or an autoencoder code), where you want likelihoods and samples from the same model.
- Comparing candidate representations by held-out log-likelihood (item 114).
- Learning how change of variables, triangular Jacobians and invertibility work before using a flow library.

## How it works
- One layer with mask m (1 = fixed): z_fixed = x_fixed; z_free = x_free exp(s(x_fixed)) + t(x_fixed), where (s, t) come from an MLP of the fixed coordinates only, and s = 2 tanh(raw) is bounded.
- The Jacobian is triangular, so log|det| = sum of s over the free coordinates. The inverse is x_free = (z_free - t) exp(-s).
- Stacking layers with alternating masks lets every coordinate be transformed.
- Loss = mean [ 0.5 |z|^2 + (d/2) log 2 pi - log|det| ]. Backprop passes through each layer in reverse: the fixed coordinates get g + (gradient through the net), the free ones g exp(s); the s-gradient is g x exp(s) - 1 (the -1 is the log-determinant term).

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/109-affine-coupling-flow/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "109-affine-coupling-flow",
      "seed": 7,
      "coupling_layers": 6,
      "test_nll_per_cell": {
        "before_training": 2.531,
        "after_training": 1.274,
        "single_gaussian": 1.928
      },
      "invertibility_max_abs_error": 1.55e-15,
      "logdet_vs_numerical_jacobian_max_abs_error": 1.47e-08,
      "median_distance_to_nearest_training_point": {
        "generated": 0.0329,
        "held_out_real": 0.0332
      }
    }

</details>

## Reading the result
The data are a two-moons population in two dimensions (500 training points, 500 held out, noise sd 0.1); the flow has 6 coupling layers with 32-unit hidden layers, trained for 1500 full-batch Adam steps.

- Held-out negative log-likelihood per cell drops from 2.531 at initialisation (close to the identity map) to 1.274 after training. A single full-covariance Gaussian reaches only 1.928, so the flow has learned the curved, two-armed shape and not just the mean and covariance.
- The inverse reproduces the input to 1.55e-15 and the analytic log-determinant agrees with a numerical Jacobian to 1.47e-08, so the likelihood is exact up to rounding.
- Generated points sit as close to the training data as fresh real points do (median nearest-training-point distance 0.0329 against 0.0332), so samples fall on the moons rather than in the gap between them.

## Use it in your own project
`Flow(d, n_layers, hidden, rng)` with `.log_prob(x)`, `.sample(n, rng)`, `.forward(x)`, `.inverse(z)` and `train(flow, x)`; `x` is (rows, d) with d a handful of dimensions, standardised. Use it on PCA or autoencoder codes, not on thousands of genes. Condition on a stage by appending it to the net input. For anything larger use PyTorch with a flow library, and keep the numerical log-determinant check.

## Limits
- Two-dimensional toy with full-batch training; high-dimensional flows need batching, normalisation layers and care.
- Flows can assign high density to off-data regions between modes; check samples, not only likelihood.
- Discrete counts need dequantisation or a different model; this flow is for continuous coordinates.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
