# Methods Kit 132 — Direct versus indirect targets from a knockdown time course

**Area:** Perturbation modelling · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

After a fast, inducible loss of a regulator, direct targets change first and genes downstream of those targets change later. The time of the response is therefore evidence about the path from regulator to gene, which a single end-point measurement cannot give. This item turns a time course into direct and indirect target calls.

**Background:** onset-latency ordering of responses in time-resolved perturbation experiments with a first-order response model; this is a general idea used with inducible degron and CRISPRi time courses, not tied to one paper. A minimal NumPy illustration.

## Where it helps
Inducible degron, CRISPRi or drug-withdrawal time courses with bulk or pseudobulk expression at several time points; separating primary from secondary effects when building regulatory networks from perturbation data.

## How it works
A gene that relaxes to its new level at rate k after a step follows x(t) = A (1 - exp(-k t)), so its half-response time is ln(2) / k. A gene driven by another responding gene adds a second relaxation step, so its half-time is longer than the half-time of its regulator. The half-time is read from the curve normalised by its plateau (the mean of the last six time points) and found by linear interpolation after a three-point moving average. Genes whose plateau is below five standard errors of the plateau mean are not responding. The log half-times of responding genes are split by the best 1D two-means threshold into early and late groups.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/132-direct-indirect-targets-time-course/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "132-direct-indirect-targets-time-course",
      "seed": 7,
      "genes": {
        "direct": 30,
        "indirect": 30,
        "unchanged": 60
      },
      "responding_called": 60,
      "unchanged_called_responding": 0,
      "median_half_time_hours": {
        "direct": 0.942,
        "indirect": 2.201,
        "first_order_prediction_median_direct": 0.86
      },
      "split_threshold_hours": 1.375,
      "classification_accuracy_on_changed_genes": 0.983
    }

## Reading the result
Among 60 genes with a planted effect and 60 unchanged genes, exactly the 60 changed genes are called responding, with no unchanged gene called. Median half-times are 0.942 h for direct and 2.201 h for indirect genes (the first-order prediction for the direct group is 0.86 h; the measured value is a little higher because of smoothing and interpolation on a 0.5 h grid). The split threshold is 1.375 h and 98.3% of changed genes are classified correctly.

## Use it in your own project
    from tool import half_time, two_means_1d
    th = half_time(times, curve, plateau)           # one gene; curve and times are 1D
    thr, late = two_means_1d(np.log(half_times))

Use time points denser than the fastest expected half-time and a time-zero baseline. Estimate the plateau from a late window that has actually settled. For real data pool cells into pseudobulks per time point and replicate.

## Limits
The split into exactly two groups assumes a cascade with one step of delay; deeper cascades, slow RNA turnover and feedback blur the groups. RNA half-life sets a floor on the half-time of every gene, so a stable transcript can look indirect. Synergistic regulation by several regulators breaks the single-path picture. A threshold from the data is only meaningful if both groups are present.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
