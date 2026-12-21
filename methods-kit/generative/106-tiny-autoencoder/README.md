# Methods Kit 106 — A tiny autoencoder in NumPy with hand-written backprop

**Area:** generative · **Kind:** build · **Runtime:** ~3 s · **Dependencies:** NumPy

An autoencoder squeezes expression into a short code and rebuilds it. With a nonlinear hidden layer it can follow curved structure that PCA needs several axes for. This item writes the whole thing by hand (forward pass, backpropagation, Adam), shows the gradient check, and compares a one-dimensional autoencoder with one-dimensional PCA on a bent trajectory.

**Background:** Autoencoders as nonlinear dimension reduction (Hinton & Salakhutdinov, Science 2006; the earlier linear-case link to PCA is Baldi & Hornik, Neural Networks 1989). This is a minimal NumPy implementation of the idea, not a copy of any single-cell autoencoder package.

## Where it helps
- A continuous developmental trajectory that bends through expression space: one latent coordinate can act as a pseudotime-like axis.
- A learned decoder `decode(z)` is a generative model of the mean expression along the trajectory, which can be sampled or interpolated (items 108, 117).
- Learning the mechanics of backpropagation before moving to a deep-learning library.

## How it works
- Encoder z = W2 tanh(W1 x + b1) + b2; decoder x_hat = W4 tanh(W3 z + b3) + b4.
- Loss = (1/2n) sum |x_hat - x|^2. Backward pass: dL/dx_hat = (x_hat - x)/n; for each layer, dW = input^T g, db = sum g, g_prev = g W^T times (1 - tanh^2) for hidden layers. The decoder's input gradient is the encoder's output gradient.
- Adam (lr 0.01) on full batches; the dataset is small enough.
- The test suite compares every analytic gradient with central finite differences (relative error below 1e-5).

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/106-tiny-autoencoder/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "106-tiny-autoencoder",
      "seed": 7,
      "cells": 400,
      "genes": 12,
      "train_loss_first_last": [
        5.7898,
        0.0351
      ],
      "test_reconstruction_loss": {
        "autoencoder_1d": 0.0379,
        "pca_1d": 1.3361,
        "noise_floor": 0.0384
      },
      "latent_vs_true_pseudotime_abs_spearman": 0.999
    }

</details>

## Reading the result
The data are 400 cells on a bent one-dimensional trajectory through 12 genes plus Gaussian noise (sd 0.08); 300 cells train and 100 are held out.

- Training loss falls from 5.79 to 0.035.
- On the held-out cells the one-dimensional autoencoder reaches a reconstruction loss of 0.0379, about the noise floor of 0.0384 (half the genes times the noise variance). One-dimensional PCA gets 1.336, 35 times worse, because a straight line cannot follow the bend.
- The single latent coordinate orders held-out cells almost perfectly along the true pseudotime (absolute Spearman correlation 0.999; the sign of a latent axis is arbitrary).
- The noise floor is an expectation, so a held-out loss slightly below it, as here, is sampling variation and not a sign of leakage.

## Use it in your own project
`Autoencoder(genes, latent, hidden, rng)` with `.encode(x)`, `.decode(z)`, `.loss_and_grads(x)`, and `train(ae, x, epochs, lr)`; `x` is (cells, genes), ideally log-normalised and centred. Hold out cells to choose the latent size and number of epochs, and add weight decay or noise for regularisation. For real data use PyTorch or JAX and reuse the gradient check idea to verify custom layers; for single-cell counts use a count likelihood (item 107).

## Limits
- Full-batch training and a single hidden layer; real data need minibatches, more width and regularisation.
- Squared error assumes roughly Gaussian noise, which is wrong for raw counts.
- The latent has no probabilistic structure: it cannot be sampled from without a prior (item 107).

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
