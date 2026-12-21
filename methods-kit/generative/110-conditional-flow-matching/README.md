# Methods Kit 110 — Conditional flow matching in low dimensions

**Area:** generative · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

Flow matching trains a velocity field that carries Gaussian noise to the data along an ordinary differential equation, using nothing more than a regression loss. This item implements the simplest version (straight-line paths between independent noise and data points) with a small MLP and hand-written backprop, samples by integrating the ODE, and checks the method against the closed-form optimal field for a Gaussian target.

**Background:** Flow matching (Lipman, Chen, Ben-Hamu, Nickel & Le, ICLR 2023); the closely related rectified flow (Liu, Gong & Liu, ICLR 2023); conditional flow matching with minibatch couplings (Tong et al., TMLR 2024). This is a minimal NumPy implementation of the basic conditional flow matching objective with independent couplings.

## Where it helps
- A generator for cells in a low-dimensional space (a few PCs, an autoencoder code or 2D/3D coordinates) when the population has several states and a single Gaussian is too crude.
- Conditioning on time or stage: appending a stage variable to the network input gives a conditional generator for developmental time courses (see item 117 for interpolating across a condition).
- The same regression trick underlies modern single-cell trajectory models that learn flows between time points; learning it at toy scale makes those papers easier to read.

## How it works
- Draw x0 ~ N(0, I), a data point x1 and t ~ U(0, 1). Form x_t = (1 - t) x0 + t x1 (optionally plus a little noise sigma).
- Regress the network on the velocity of that straight line: loss = mean || v(x_t, t) - (x1 - x0) ||^2. The minimiser is v*(x, t) = E[x1 - x0 | x_t = x], whose ODE dx/dt = v*(x, t) carries N(0, I) at t = 0 to the data distribution at t = 1.
- For a Gaussian target x1 ~ N(mu, s^2 I) the minimiser is closed form: v*(x, t) = mu + (t s^2 - (1 - t)) / ((1 - t)^2 + t^2 s^2) (x - t mu). The tests integrate it and use it to check a trained net.
- The network is a tanh MLP on [x, t]; Adam with a learning rate decaying from 3e-3 to 3e-4, minibatches of 256, 8000 steps.
- Sampling integrates the ODE with Euler or midpoint steps. The learned paths are curved, so too few Euler steps lands samples near the cluster mean.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/110-conditional-flow-matching/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "110-conditional-flow-matching",
      "seed": 7,
      "training_cells": 2000,
      "cfm_loss_first100_last100": [
        4.54,
        3.563
      ],
      "energy_distance_to_held_out": {
        "flow_matching_midpoint_50_steps": 0.007,
        "single_gaussian": 0.1577,
        "fresh_real_cells_floor": 0.008
      },
      "energy_distance_by_euler_steps": {
        "1": 1.2931,
        "2": 0.2757,
        "4": 0.0776,
        "16": 0.0155,
        "64": 0.0085
      },
      "state_fractions": {
        "true": [
          0.5,
          0.3,
          0.2
        ],
        "generated": [
          0.465,
          0.304,
          0.231
        ]
      }
    }

</details>

## Reading the result
The population is three Gaussian cell states in 2D with weights 0.5 / 0.3 / 0.2 (sd 0.35); 2000 cells train the field and 800 fresh cells are held out. Quality is the energy distance to the held-out cells (0 means the same distribution).

- The flow-matching loss falls from 4.54 to 3.563 and stays well above zero, as it should: the target x1 - x0 is random given x_t, so the loss floor is the conditional variance, not 0.
- With 50 midpoint steps the generated cells reach an energy distance of 0.007, the same as a fresh draw of 800 real cells (0.008); the difference is sampling noise. A single Gaussian fitted to the same cells gets 0.1577.
- The number of Euler steps matters: one step gives 1.2931 (every sample lands near the overall mean), 4 steps 0.0776, 16 steps 0.0155 and 64 steps 0.0085.
- Generated state fractions are 0.465 / 0.304 / 0.231 against the true 0.5 / 0.3 / 0.2, so the model keeps all three states and roughly their sizes.

## Use it in your own project
`train_cfm(x, rng, steps, batch, hidden, lr, sigma)` returns `(params, losses)` for data `x` of shape (cells, d); `velocity(params, x, t)` evaluates the field; `sample(params, n, rng, steps, method, d)` draws new cells; `integrate(vfield, x0, steps, method)` solves any field; `energy_distance(a, b)` compares populations. Standardise the inputs, keep d small (2 to 20), and add conditioning variables as extra network inputs. For real data move to PyTorch (the `torchcfm` package implements several couplings) and keep the closed-form Gaussian check as a unit test.

## Limits
- Full-dimensional gene expression is out of scope for a NumPy MLP; work in a reduced space.
- Independent noise-data pairing gives curved paths that need many integration steps; optimal-transport couplings straighten them.
- Energy distance on 800 points cannot resolve small differences; differences below about 0.01 here are noise.
- There is no likelihood in this form (it can be computed via the ODE divergence, not done here).

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
