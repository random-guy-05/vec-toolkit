# Methods Kit 115 — Mixture density networks for conditional outputs with several modes

**Area** Generative · **Kind** build · **Dependencies** NumPy

Fit two Gaussian regression components and learn how their probabilities vary with a continuous condition. The toy example recovers two responses at the same condition.

**Background** Bishop, Aston University technical report, 1994, introduced mixture density networks. This example uses linear output heads, with latent assignments fitted by EM.

## Where it helps

Use a conditional density when a single stage, dose or position admits several distinct cell responses. A conditional mean can lie between the responses.

## How it works

A logistic gate gives the probability of each component, and each component has its own regression line and residual variance. Alternate posterior responsibilities with weighted least squares and a logistic update using the soft labels.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/115-conditional-mixture-density-regression/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "component_means_at_zero": [
        -1.999,
        2.02
      ],
      "mixture_mean_at_zero": 0.011,
      "right_component_probability": [
        0.056,
        0.5,
        0.944
      ],
      "initial_log_likelihood": -1.703,
      "final_log_likelihood": -0.691
    }

</details>

## Reading the result

Compare the two component means with the mixture mean at the centre. The right-component probability changes across the condition, while both modes remain represented.

## Use it in your own project

`fit(x, y, iterations=50)` accepts matching one-dimensional arrays. The returned gate and two regression heads take an intercept and one condition value. For larger conditional density networks use PyTorch distributions.

## Limits

Two Gaussian components are supplied in advance. Strongly overlapping components and rare modes can make the fit sensitive to initialization.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
