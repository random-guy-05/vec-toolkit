# Methods Kit 076 — Estimating a state-transition matrix from compositions over time

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

Adjacent abundance profiles can constrain a common transition matrix. This example estimates the matrix under row-sum and positivity constraints and checks whether the observed series provides enough independent compositions.

**Background:** Aggregate transition estimation, Kalbfleisch & Lawless, Canadian Journal of Statistics 1984. Simplex projection follows Duchi et al., ICML 2008. This example implements the core ideas in NumPy.

## Where it helps

Build a descriptive baseline for how relative state fractions evolve across regularly spaced stages.

## How it works

Minimise the squared error between each adjacent composition pair relation X @ P and Y. After each gradient update, project rows of P onto the probability simplex. Report the rank of X to help diagnose non-identifiability.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/076-transition-from-compositions/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "true_transition": [
        [
          0.7,
          0.24,
          0.06
        ],
        [
          0.02,
          0.79,
          0.19
        ],
        [
          0.03,
          0.07,
          0.9
        ]
      ],
      "estimated_transition_exact": [
        [
          0.7,
          0.24,
          0.06
        ],
        [
          0.02,
          0.79,
          0.19
        ],
        [
          0.03,
          0.07,
          0.9
        ]
      ],
      "residual_exact": 0.0,
      "rank": 3,
      "estimated_transition_sampling_noise": [
        [
          0.694,
          0.243,
          0.062
        ],
        [
          0.035,
          0.776,
          0.189
        ],
        [
          0.02,
          0.077,
          0.903
        ]
      ],
      "rank_constant_series": 1
    }

</details>

## Reading the result

Varied noise-free compositions recover the planted matrix. A constant trajectory has rank one and cannot determine how individual states exchange mass.

## Use it in your own project

Pass a (time points, states) array of row proportions to `estimate_transition(compositions, max_iter, tolerance)`. For richer constraints or uncertainty models use CVXPY or a multinomial model in Stan.

## Limits

Assumptions include evenly spaced snapshots and a shared, time-homogeneous process. Differences in net growth or loss can also change the observed proportions. Matrix rank alone cannot diagnose near-collinearity, so inspect singular values before giving fitted entries mechanistic meaning.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
