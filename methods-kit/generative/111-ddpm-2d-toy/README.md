# Methods Kit 111 — A denoising diffusion model on a 2D toy population

**Area:** generative · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

A denoising diffusion model generates data by learning to undo a gradual noising process. This item implements the full DDPM loop from scratch: a linear noise schedule, the closed-form forward noising, a small noise-prediction MLP with hand-written backprop, and ancestral sampling. It runs on a 2D bifurcating cell population and checks the sampler against the exact noise predictor for Gaussian data.

**Background:** Diffusion probabilistic models (Sohl-Dickstein, Weiss, Maheswaranathan & Ganguli, ICML 2015) and denoising diffusion probabilistic models with the noise-prediction loss (Ho, Jain & Abbeel, NeurIPS 2020). This is a minimal NumPy implementation of the DDPM training and sampling algorithms, with an MLP in place of a U-Net.

## Where it helps
- Generating cells in a reduced space (PCs or an autoencoder code) when the population has branches, curved trajectories or several states that a Gaussian or a single mixture cannot follow.
- Conditional generation: add a stage, perturbation or tissue label to the network input to get a conditional sampler, the pattern behind diffusion-based single-cell and spatial generators.
- Understanding the moving parts (schedule, noise prediction, reverse step) before using a library implementation.

## How it works
- Schedule: beta_t rises linearly from 0.001 to 0.1 over T = 100 steps; alpha_t = 1 - beta_t and abar_t = prod alpha_s. abar_T is about 0.005, so x_T is nearly pure noise.
- Forward process in one shot: x_t = sqrt(abar_t) x0 + sqrt(1 - abar_t) eps with eps ~ N(0, I).
- Training: pick a data point, a random t and eps, and regress the network on eps: loss = mean || eps_theta(x_t, t) - eps ||^2. The network is a tanh MLP whose input is x_t plus 8 sinusoidal features of t / T.
- Sampling (ancestral): start from x_T ~ N(0, I) and for t = T..1 set x_{t-1} = (x_t - beta_t / sqrt(1 - abar_t) eps_theta(x_t, t)) / sqrt(alpha_t) + sigma_t z, with sigma_t^2 = beta_t (the posterior variance beta_tilde_t is the other standard choice) and no noise at the last step.
- Check: for data N(mu, s^2 I) the best noise predictor is E[eps | x_t] = sqrt(1 - abar_t)(x_t - sqrt(abar_t) mu) / (abar_t s^2 + 1 - abar_t). Plugging it into the sampler must return N(mu, s^2).

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/111-ddpm-2d-toy/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "111-ddpm-2d-toy",
      "seed": 7,
      "diffusion_steps": 100,
      "abar_T": 0.0054,
      "denoising_loss_first100_last100": [
        0.782,
        0.544
      ],
      "energy_distance_to_held_out": {
        "ddpm_samples": 0.0051,
        "single_gaussian": 0.0335,
        "fresh_real_cells_floor": 0.0024
      },
      "fraction_farther_than_0.3_from_every_training_cell": {
        "ddpm_samples": 0.00125,
        "single_gaussian": 0.31875,
        "fresh_real_cells": 0.0
      },
      "branch_fractions_stem_right_left": {
        "true": [
          0.4,
          0.3,
          0.3
        ],
        "generated": [
          0.451,
          0.281,
          0.268
        ]
      },
      "oracle_noise_predictor_on_gaussian_N([1,-0.5], 0.3^2)": {
        "sample_mean": [
          0.999,
          -0.5
        ],
        "sample_sd": [
          0.307,
          0.307
        ]
      }
    }

</details>

## Reading the result
The population is a bifurcation in 2D: a progenitor stem (40% of cells) that splits into a right and a left branch (30% each), with noise sd 0.12. 2000 cells train the model, 800 fresh cells are held out.

- The denoising loss falls from 0.782 to 0.544. It cannot reach 0: at high noise levels the added noise is nearly unpredictable.
- Energy distance to held-out cells is 0.0051 for DDPM samples, against 0.0335 for a single Gaussian and 0.0024 for a fresh draw of real cells.
- The clearest difference is where samples land: 31.9% of Gaussian samples (0.31875) fall more than 0.3 from every training cell, against 0.125% for the DDPM samples and 0 for fresh real cells. The diffusion model stays on the branches; the Gaussian fills the gaps between them.
- Generated branch fractions are 0.451 / 0.281 / 0.268 against 0.4 / 0.3 / 0.3. The stem is over-represented because samples near the branch point are blurred slightly below it; a longer or wider model reduces this but does not remove it.
- With the exact noise predictor for N([1, -0.5], 0.3^2), the sampler returns means 0.999 and -0.5 and standard deviations 0.307 and 0.307, so the reverse step is implemented correctly; the small excess sd comes from using beta_t as the reverse variance with only 100 steps.

## Use it in your own project
`Schedule(T, beta_1, beta_T)`; `train_ddpm(x, rng, sched, steps, batch, hidden, lr)` returns `(params, losses)` for `x` of shape (cells, d); `ancestral_sample(eps_fn, sched, n, d, rng, variance)` with `eps_fn = lambda x, t: eps_net(params, x, t, sched.T)[0]`; `q_sample` for the forward process. Standardise the inputs first. For conditioning, append the condition to the network input in `eps_net`. For real data move to PyTorch (for example the `diffusers` library) and keep the Gaussian-oracle check as a unit test of your sampler.

## Limits
- A 2D toy with a small MLP; high-dimensional expression needs a reduced space or a much larger network.
- 100 ancestral steps are needed for every sample; faster samplers (DDIM, ODE solvers) are not implemented here.
- No likelihood is reported; DDPM gives only a variational bound.
- Energy distance on 800 points cannot separate models whose differences are below about 0.003.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
