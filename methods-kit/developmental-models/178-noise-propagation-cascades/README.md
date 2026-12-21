# Methods Kit 178 — Noise propagation in gene expression cascades

**Area:** Developmental models · **Kind:** teach · **Runtime:** < 1 s · **Dependencies:** NumPy

Simulate fluctuations around the operating point of a two-stage expression cascade. The exact Gaussian transition makes it possible to separate the upstream noise that propagates downstream from fluctuations introduced in the second stage.

**Background** Linear noise propagation in biochemical networks as in Paulsson, Nature (2004). This is a two-state Gaussian approximation.

## Where it helps

Use the model to interpret fluctuations or covariance between two time-resolved reporters near a steady operating point. It shows which parts of an observed association could result from shared upstream fluctuations.

## How it works

State X decays at rate a and state Y at rate b, driven by gX. At equilibrium the covariance satisfies a continuous Lyapunov equation, giving var(X)=σₓ²/(2a), cov(X,Y)=g var(X)/(a+b), and var(Y)=(g cov(X,Y)+σᵧ²/2)/b. A time-step innovation has covariance Σ−AΣAᵀ for the exact state-transition matrix A.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/178-noise-propagation-cascades/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "by_downstream_decay": {
        "0.4": {
          "theoretical_covariance": [
            [
              0.20417,
              0.10208
            ],
            [
              0.10208,
              0.22217
            ]
          ],
          "empirical_covariance": [
            [
              0.19676,
              0.1003
            ],
            [
              0.1003,
              0.22298
            ]
          ]
        },
        "2.5": {
          "theoretical_covariance": [
            [
              0.20417,
              0.04414
            ],
            [
              0.04414,
              0.01701
            ]
          ],
          "empirical_covariance": [
            [
              0.19587,
              0.04193
            ],
            [
              0.04193,
              0.01632
            ]
          ]
        }
      }
    }

</details>

## Reading the result

Empirical and theoretical covariances are close. Faster downstream decay reduces the induced covariance and the variance of the downstream reporter in this example.

## Use it in your own project

Use stationary_covariance to compare scale predictions and simulate for equally sampled fluctuations. Centre measured trajectories before treating them as deviations and check whether variation across specimens calls for a separate model. Statsmodels offers linear Gaussian state-space models for inference with measurement noise.

## Limits

Gaussian deviations can be negative and are appropriate near an operating point. This cannot capture count discreteness, state changes, nonlinear responses or transcriptional bursts.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
