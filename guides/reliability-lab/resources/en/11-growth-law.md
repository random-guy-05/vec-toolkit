# Linear radius and constant log growth imply different midpoints

**English · Reliability Lab 11 · Worked reliability exercise**

Two endpoint sizes do not uniquely identify an intermediate growth law. Linear interpolation in radius and linear interpolation in log radius both fit the endpoints, but produce different middle values. Choosing one is a model assumption and should not be mistaken for information about an unseen specimen.

## Run the exercise

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 11 --seed 7
```

## Your exercise

What midpoint follows from each assumption between radii 100 and 400?

## Reference output: seed 7

```json
{
  "early_radius": 100.0,
  "late_radius": 400.0,
  "linear_midpoint": 250.0,
  "constant_log_growth_midpoint": 200.0
}
```

## Interpret the result

Linear radius gives 250. Constant log growth gives the geometric mean, 200. Both calculations are correct under their respective assumptions; neither alone establishes the true intermediate radius.

## Try another case

Evaluate both curves at fractions 0.25 and 0.75. Explain which assumption makes relative growth constant.

## Limits

Published score anchors must not be inverted to recover a hidden size. This exercise uses invented endpoints and does not compute a challenge target property.

English is the canonical factual source. Other language editions share this executable experiment. They are machine-assisted and have not been certified by native speakers. Corrections are welcome.

[Source code](../../tools/experiments.py) · [Canonical English](../en/11-growth-law.md) · [Sources and scope](../../SOURCES.md)
