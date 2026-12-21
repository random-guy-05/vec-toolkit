# Nearly tied eigenvalues make PCA directions unstable

**English · Reliability Lab 09 · Worked reliability exercise**

PCA directions are not uniquely determined within a repeated-eigenvalue subspace. A tiny covariance perturbation can rotate the selected leading direction substantially while barely changing the covariance matrix. Registration based on that direction may inherit numerical instability even when the point cloud itself changed very little.

## Run the exercise

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 09 --seed 7
```

## Your exercise

How can a tiny perturbation rotate the leading direction by roughly 45 degrees?

## Reference output: seed 7

```json
{
  "covariance_perturbation": 1.4142135623730952e-08,
  "principal_axis_angle_degrees": 45.00000000000001,
  "eigenvalues": [
    0.1,
    1.0,
    1.0
  ]
}
```

## Interpret the result

The unperturbed covariance has two equal largest eigenvalues. Any orthonormal basis in their plane is valid. The perturbation chooses a different basis; the large axis-angle change does not imply a comparable change in the underlying shape.

## Try another case

Replace one leading eigenvalue by 1.2. Repeat the calculation and compare its sensitivity.

## Limits

An axis sign flip is a separate ambiguity. A stable subspace does not guarantee stable individual axes. This example does not prove an error in any particular scorer.

English is the canonical factual source. Other language editions share this executable experiment. They are machine-assisted and have not been certified by native speakers. Corrections are welcome.

[Source code](../../tools/experiments.py) · [Canonical English](../en/09-pca-eigenvalue-gap.md) · [Sources and scope](../../SOURCES.md)
