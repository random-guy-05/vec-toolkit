# A common cross-type shift is not automatically technical

**English · Reliability Lab 13 · Worked reliability exercise**

A median shift across cell types can separate a shared component from type-specific residuals algebraically. Calling the shared component a technical batch effect requires an additional assumption: broad biological regulation can also be shared. The decomposition alone cannot identify its cause.

## Run the exercise

[Setup and editions](../../README.md)

```sh
python3 tools/experiments.py --lesson 13 --seed 7
```

## Your exercise

What shared component is recovered, and which interpretation remains unidentifiable?

## Reference output: seed 7

```json
{
  "observed_type_deltas": [
    [
      -1.0,
      1.5
    ],
    [
      -1.0,
      -0.5
    ],
    [
      -1.0,
      0.5
    ]
  ],
  "common_component": [
    -1.0,
    0.5
  ],
  "residual": [
    [
      0.0,
      1.0
    ],
    [
      0.0,
      -1.0
    ],
    [
      0.0,
      0.0
    ]
  ],
  "caveat": "Common biology and batch remain confounded without additional assumptions."
}
```

## Interpret the result

In the constructed example the median recovers the component deliberately named technical. Replacing that label with a common biological response leaves the observed numbers unchanged. The numerical recovery is valid; the causal label needs outside evidence.

## Try another case

Add the same biological effect to all types. Check whether the median-based procedure can distinguish it from a batch effect.

## Limits

Removing a shared shift may remove genuine biology. Use matched controls, replication or an explicit model when making a technical interpretation.

English is the canonical factual source. Other language editions share this executable experiment. They are machine-assisted and have not been certified by native speakers. Corrections are welcome.

[Source code](../../tools/experiments.py) · [Canonical English](../en/13-common-shift-confounding.md) · [Sources and scope](../../SOURCES.md)
