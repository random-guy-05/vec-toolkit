# Reliability Lab

[Source code](../tools/experiments.py) · [Sources](../SOURCES.md)

<a id="lesson-01"></a>

## 01 · When normalized expression cannot recover molecule counts

CP10K normalization removes the row total before applying log1p. The smallest positive value is one molecule only when the original row contains a single-molecule observation. A row whose positive counts share an integer factor loses that factor. Treating its smallest positive value as one therefore returns a scaled-down count row.

```sh
python3 tools/experiments.py --lesson 01 --seed 7
```

Why does the first recovered row disagree with the input while its normalized expression is unchanged?

```json
{
  "input_counts": [
    [
      2.0,
      4.0,
      8.0
    ],
    [
      1.0,
      3.0,
      5.0
    ]
  ],
  "recovered_counts": [
    [
      1.0,
      2.0,
      4.0
    ],
    [
      1.0,
      3.0,
      5.0
    ]
  ],
  "exact_rows": 1,
  "lesson": "Normalization loses a common integer factor."
}
```

The row [2,4,8] and [1,2,4] have identical proportions. Both produce the same normalized expression; no inverse of that normalized row can distinguish them. The [1,3,5] row has an observed single molecule and is recovered in this example.

### Try another case

Replace the first input row by [3,6,12], then [1,6,12]. Predict which row is identifiable under this particular decoder.

### Limits

Exact recovery in a toy row does not establish recovery for a dataset. Prefer a measured count layer; record the normalization convention and any fractional segmentation counts.

<a id="lesson-02"></a>

## 02 · Stochastic rounding without systematic molecule loss

Segmentation or allocation may produce fractional counts. Converting them to integers by truncation systematically lowers their expectation. Stochastic rounding adds a Bernoulli draw for the fractional part, preserving each input's expectation while adding sampling variability. It is a modeling choice, not proof of the true molecular observation process.

```sh
python3 tools/experiments.py --lesson 02 --seed 7
```

Which operation preserves 0.2, 0.7, 1.4 and 3.8 on average?

```json
{
  "target": [
    0.2,
    0.7,
    1.4,
    3.8
  ],
  "floor": [
    0.0,
    0.0,
    1.0,
    3.0
  ],
  "randomized_mean": [
    0.202,
    0.70021,
    1.39812,
    3.79941
  ],
  "max_error": 0.0020000000000000018
}
```

Flooring maps the values to 0, 0, 1 and 3. Across many independent rounds, stochastic rounding approaches the original values. The script measures the maximum empirical mean error and checks it is small at its declared sample size.

### Try another case

Reduce the number of draws from 100000 to 100. Repeat with several seeds and explain why individual empirical errors grow.

### Limits

Unbiased expectation does not mean every draw is accurate, nor that random rounding is appropriate for every downstream method. Preserve the original fractional layer and record the random seed.

<a id="lesson-03"></a>

## 03 · Why clipping an additive expression shift changes its mean

A constant shift would move a mean by that constant on an unconstrained real line. Expression predictions must be nonnegative. Applying max(x+d,0) clips some cells and makes the resulting mean a nonlinear function of d. A proposed pseudobulk correction can therefore miss its intended target even when its arithmetic looked exact before clipping.

```sh
python3 tools/experiments.py --lesson 03 --seed 7
```

Does subtracting 0.5 from every entry reduce the mean by exactly 0.5 after clipping?

```json
{
  "original_mean": 1.0,
  "shift": -0.5,
  "intended_mean": 0.5,
  "clipped_mean": 0.75
}
```

No. The zeros cannot become negative, so their intended decrease disappears. The actual clipped mean exceeds the intended mean. This is a numerical consequence of the transformation, independent of biological interpretation.

### Try another case

Change the fraction of zeros, keeping the nonzero values fixed. Plot the difference between intended and clipped means.

### Limits

The lesson does not prescribe a replacement model. Hurdle, multiplicative, molecule-level and constrained methods make different assumptions that need separate validation.

<a id="lesson-04"></a>

## 04 · Spatial support when zero-expression ranks are tied

Many cells have the same zero expression value. A quantile transform that activates some zeros must resolve those ties somehow. Random resolution scatters new detections. A local-support rule places them near cells with measured support. That choice changes spatial organization even when the number of activated cells is held fixed.

```sh
python3 tools/experiments.py --lesson 04 --seed 7
```

Which two zero cells are selected by the local-support ordering?

```json
{
  "zero_cells": [
    0,
    1,
    2,
    3
  ],
  "random_activation": [
    2,
    3
  ],
  "supported_activation": [
    1,
    0
  ],
  "support": [
    0.9,
    0.8,
    0.2,
    0.1,
    2.0
  ]
}
```

The two cells with support 0.9 and 0.8 are selected. A random rule may or may not choose the same pair. The exercise compares mechanisms, rather than claiming that one random draw demonstrates universal superiority.

### Try another case

Reverse the support vector. Keep the activation count fixed and compare the selected cells again.

### Limits

Spatial smoothing can spread artifacts or reinforce existing annotation errors. Support is a prediction assumption, not hidden target evidence. Validate the rule on released-stage holdouts.

<a id="lesson-05"></a>

## 05 · Normalization and temporal mixing do not commute

Mixing raw counts and then normalizing differs from normalizing each endpoint and then mixing its log expression. Row totals and log1p introduce nonlinearities. These constructions express different assumptions about whether molecules, proportions or logged measurements evolve between stages. A time weight alone does not make them equivalent.

```sh
python3 tools/experiments.py --lesson 05 --seed 7
```

Why are the two midpoint vectors different even though both use weight 0.5?

```json
{
  "normalize_after_mix": [
    9.115140186122302,
    6.813544494621113
  ],
  "mix_after_normalize": [
    4.6052201834882585,
    4.6052201834882585
  ],
  "difference": 5.0215609817365605
}
```

The raw rows [10,0] and [0,1] have different totals. Mixing counts gives the first gene more molecules; normalizing each endpoint first removes that depth difference. Averaging the logs then adds another nonlinear operation.

### Try another case

Set both endpoint row totals equal, then compare the two operations again. Separate the total-count effect from the log effect.

### Limits

Neither order is automatically a better biological model. State the modeled quantity and test alternatives without using held-out target measurements.

<a id="lesson-06"></a>

## 06 · A changed observed fraction need not mean population growth

Cell-type proportions depend on which tissue enters the observed field of view. Removing many cells of one type increases another type's fraction without adding a single cell of that second type. Comparing only normalized proportions can conflate developmental growth with dissection, cropping or sampling changes.

```sh
python3 tools/experiments.py --lesson 06 --seed 7
```

Did the second population grow when its observed fraction increased?

```json
{
  "early_counts": [
    900,
    100
  ],
  "late_counts": [
    90,
    100
  ],
  "early_fraction": [
    0.9,
    0.1
  ],
  "late_fraction": [
    0.47368421052631576,
    0.5263157894736842
  ],
  "unchanged_heart_count": true,
  "warning": "A changed observed fraction need not mean more heart cells."
}
```

Its count remains 100. The first population shrinks from 900 observed cells to 90, so the unchanged second population occupies a larger share. Absolute observed counts still do not establish absolute organism-level abundance when sampling changes.

### Try another case

Keep the total observed count fixed and move cells between populations. Explain how that is a different mechanism with a similar proportion change.

### Limits

The toy counts describe an observation mechanism. They do not reveal any challenge target's field of view or prescribe a crop for a prediction.

<a id="lesson-07"></a>

## 07 · A negative unbiased MMD estimate can be valid

The population squared kernel distance is nonnegative. Its finite-sample unbiased estimator removes within-sample diagonal terms and can be negative. A biased empirical squared distance includes those terms and behaves differently. Confusing the population quantity with its estimator can cause a valid negative estimate to be incorrectly rejected or silently clipped.

```sh
python3 tools/experiments.py --lesson 07 --seed 7
```

Why is the unbiased estimate negative while the biased estimate is nonnegative?

```json
{
  "unbiased_mmd_squared": -0.8617044036602768,
  "biased_mmd_squared": 0.0029603131031104013,
  "population_distance_nonnegative": true
}
```

The diagonal correction changes the finite-sample estimate. The script calculates both expressions on two nearby two-point samples and verifies their signs. A negative estimate is not evidence that the population distance is negative.

### Try another case

Move the second sample farther away. Track both estimators while keeping the kernel fixed.

### Limits

This uses an explicitly defined one-dimensional Gaussian kernel, not the full official scorer with its fitted representation and bandwidth choices. Do not compare these toy values to board skills.

<a id="lesson-08"></a>

## 08 · A fixed neighbour count changes physical scale with density

A k-nearest-neighbour summary uses a fixed number of cells, not a fixed physical radius. On the same domain, denser sampling makes those neighbours closer. Changing prediction sample size can therefore change the physical scale of a local average even when the underlying tissue distribution is unchanged.

```sh
python3 tools/experiments.py --lesson 08 --seed 7
```

How far does a 15-neighbour span extend on increasingly dense unit segments?

```json
{
  "domain_length": 1,
  "fixed_neighbor_count": 15,
  "physical_span": {
    "100": 0.15151515151515152,
    "1000": 0.015015015015015015,
    "10000": 0.0015001500150015
  }
}
```

The script uses an endpoint and equally spaced positions. Its one-sided 15-step span decreases with sample size. This is a deliberately simple scale calculation, not an exact model of an interior three-dimensional neighbourhood.

### Try another case

Hold a physical radius fixed instead. Count how many sampled cells fall inside it at each density.

### Limits

Cell count is not a biological size prediction. Sampling and neighbourhood scale are still relevant statistical considerations; use the official scorer for an actual local-metric analysis.

<a id="lesson-09"></a>

## 09 · Nearly tied eigenvalues make PCA directions unstable

PCA directions are not uniquely determined within a repeated-eigenvalue subspace. A tiny covariance perturbation can rotate the selected leading direction substantially while barely changing the covariance matrix. Registration based on that direction may inherit numerical instability even when the point cloud itself changed very little.

```sh
python3 tools/experiments.py --lesson 09 --seed 7
```

How can a tiny perturbation rotate the leading direction by roughly 45 degrees?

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

The unperturbed covariance has two equal largest eigenvalues. Any orthonormal basis in their plane is valid. The perturbation chooses a different basis; the large axis-angle change does not imply a comparable change in the underlying shape.

### Try another case

Replace one leading eigenvalue by 1.2. Repeat the calculation and compare its sensitivity.

### Limits

An axis sign flip is a separate ambiguity. A stable subspace does not guarantee stable individual axes. This example does not prove an error in any particular scorer.

<a id="lesson-10"></a>

## 10 · Rotation alignment needs a determinant constraint

An unconstrained orthogonal least-squares fit may choose a reflection. Proper rotations have determinant +1 and preserve handedness. The determinant correction in a Kabsch-style fit changes the optimization domain, so a reflected target generally cannot have the same perfect fit under proper rotations.

```sh
python3 tools/experiments.py --lesson 10 --seed 7
```

Why does the zero-error unconstrained fit have determinant -1?

```json
{
  "unconstrained_determinant": -1.0000000000000007,
  "proper_determinant": 1.0000000000000016,
  "unconstrained_error": 6.891658975852732e-15,
  "proper_error": 15.367278961474724
}
```

The synthetic target reflects one coordinate of the source. An orthogonal reflection fits it exactly, while the proper-rotation fit must retain determinant +1 and has nonzero residual error. Translation is irrelevant here because the test isolates the linear part.

### Try another case

Generate the target with a known determinant +1 rotation instead of a reflection. Compare both fitted residuals.

### Limits

Reflection-invariant summaries cannot establish laterality. This numerical example does not certify the handedness sensitivity of any challenge metric.

<a id="lesson-11"></a>

## 11 · Linear radius and constant log growth imply different midpoints

Two endpoint sizes do not uniquely identify an intermediate growth law. Linear interpolation in radius and linear interpolation in log radius both fit the endpoints, but produce different middle values. Choosing one is a model assumption and should not be mistaken for information about an unseen specimen.

```sh
python3 tools/experiments.py --lesson 11 --seed 7
```

What midpoint follows from each assumption between radii 100 and 400?

```json
{
  "early_radius": 100.0,
  "late_radius": 400.0,
  "linear_midpoint": 250.0,
  "constant_log_growth_midpoint": 200.0
}
```

Linear radius gives 250. Constant log growth gives the geometric mean, 200. Both calculations are correct under their respective assumptions; neither alone establishes the true intermediate radius.

### Try another case

Evaluate both curves at fractions 0.25 and 0.75. Explain which assumption makes relative growth constant.

### Limits

Published score anchors must not be inverted to recover a hidden size. This exercise uses invented endpoints and does not compute a challenge target property.

<a id="lesson-12"></a>

## 12 · Cropping can change RMS radius without biological growth

RMS radius summarizes the observed cloud around its own centroid. A central crop removes distant points and reduces that radius even if every retained position is unchanged. A size trajectory fitted across specimens with different fields of view may partly describe observation rather than growth.

```sh
python3 tools/experiments.py --lesson 12 --seed 7
```

Why does the cropped synthetic cloud have a smaller RMS radius?

```json
{
  "full_rms": 1.7226292470793867,
  "cropped_rms": 1.0827934049272807,
  "retained_cells": 4852,
  "biological_growth": 0
}
```

The crop removes points farther than 1.5 from the original center. The retained cloud is more concentrated. No biological motion or developmental time has been simulated, so the difference is entirely an observation effect.

### Try another case

Crop only one side and re-center each cloud. Compare the resulting centroid and RMS changes.

### Limits

A central spherical crop is an illustrative mechanism, not a reconstruction of an actual dissection. Field-of-view correction requires evidence beyond this toy example.

<a id="lesson-13"></a>

## 13 · A common cross-type shift is not automatically technical

A median shift across cell types can separate a shared component from type-specific residuals algebraically. Calling the shared component a technical batch effect requires an additional assumption: broad biological regulation can also be shared. The decomposition alone cannot identify its cause.

```sh
python3 tools/experiments.py --lesson 13 --seed 7
```

What shared component is recovered, and which interpretation remains unidentifiable?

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

In the constructed example the median recovers the component deliberately named technical. Replacing that label with a common biological response leaves the observed numbers unchanged. The numerical recovery is valid; the causal label needs outside evidence.

### Try another case

Add the same biological effect to all types. Check whether the median-based procedure can distinguish it from a batch effect.

### Limits

Removing a shared shift may remove genuine biology. Use matched controls, replication or an explicit model when making a technical interpretation.

<a id="lesson-14"></a>

## 14 · A local validation board can reverse official method rankings

A local surrogate is useful for model selection only to the extent that its ordering transfers to the intended evaluation. High local scores alone provide no such evidence. Tie-aware rank comparisons can reveal reversed or uninformative ordering without attempting to reconstruct any hidden target property.

```sh
python3 tools/experiments.py --lesson 14 --seed 7
```

What does a Spearman correlation of -1 imply for these four completed predictions?

```json
{
  "local_scores": [
    1.0,
    2.0,
    2.0,
    4.0
  ],
  "official_scores": [
    4.0,
    2.0,
    2.0,
    1.0
  ],
  "tie_aware_spearman": -1.0,
  "constant_series_correlation": null
}
```

The local and official orderings reverse exactly, including the tied middle pair. A constant score vector has undefined rank correlation; the script reports null rather than inventing zero agreement or a winner.

### Try another case

Change one official score to break a tie. Recompute the ranks rather than assigning arbitrary distinct ranks to equal values.

### Limits

Four methods are a small descriptive sample. No significance claim or unseen-score forecast follows. Returned scores may select completed predictions, not reconstruct hidden target measurements.

<a id="lesson-15"></a>

## 15 · Cell-level splits can share every biological specimen

Splitting cells randomly does not necessarily hold out biological specimens. If cells from the same embryos appear on both sides, shared specimen effects can make generalization look better than it is. Grouped splitting changes the unit of evaluation from cells to the biological group of interest.

```sh
python3 tools/experiments.py --lesson 15 --seed 7
```

How many specimen IDs occur on both sides of each split?

```json
{
  "cell_split_shared_specimens": 6,
  "specimen_split_shared_specimens": 0,
  "total_specimens": 6
}
```

The random cell split shares specimen IDs between train and test. The explicit specimen split shares none. Each specimen contains multiple cells, so the number of cells should not be interpreted as the number of independent embryos.

### Try another case

Make two specimen IDs aliases for the same embryo. Explain why a literal string-overlap check would miss that dependency.

### Limits

A zero-overlap identifier check cannot prove absence of every form of leakage. It depends on correct metadata and a scientifically appropriate grouping variable.

<a id="lesson-16"></a>

## 16 · Many hyperparameter variants are not independent method families

A table may contain many predictions but only a few distinct modeling families. Strong pooled correlation can reflect between-family differences while saying little about selecting nearby variants within a family. Counting every row as independent overstates the breadth of validation evidence.

```sh
python3 tools/experiments.py --lesson 16 --seed 7
```

How do pooled and within-family correlations differ in this synthetic table?

```json
{
  "pooled_spearman": 0.9352941176470588,
  "within_family_spearman": [
    0.39999999999999997,
    0.39999999999999997,
    -0.7999999999999999,
    -0.39999999999999997
  ],
  "independent_families": 4,
  "variants": 16,
  "lesson": "Many variants do not create many independent method families."
}
```

The table deliberately gives each family a strong shared signal and small independent within-family noise. Inspect both summaries. The precise within-family values depend on the seed; their variability is part of the lesson, not a result to optimize away.

### Try another case

Increase the number of variants within each family without adding families. Distinguish what information grows and what stays fixed.

### Limits

Neither a pooled nor a within-family correlation alone establishes generalization. Group structure, sample size, and prospective evaluation matter; do not infer a confidence level from row count.

<a id="lesson-17"></a>

## 17 · Every type can increase while aggregate expression decreases

An aggregate expression mean depends on both within-type expression and cell-type proportions. A strong change in mixture can reverse the aggregate direction even when each type changes in the same direction. This is why a pseudobulk shift does not uniquely identify a within-cell response.

```sh
python3 tools/experiments.py --lesson 17 --seed 7
```

Why does the aggregate fall when both type means increase?

```json
{
  "type_means_before": [
    1.0,
    8.0
  ],
  "type_means_after": [
    2.0,
    9.0
  ],
  "aggregate_before": 7.3,
  "aggregate_after": 2.7
}
```

The mixture moves from mostly high-expression cells to mostly low-expression cells. Its composition effect outweighs the increase within each type. The script displays the type means and the resulting aggregate means so both mechanisms remain visible.

### Try another case

Keep the proportions fixed while retaining the same type means. Compare the aggregate direction with the changing-mixture result.

### Limits

Two invented types illustrate non-identifiability. Real annotations may change across stages, and a missing label need not mean a biologically absent population.

<a id="lesson-18"></a>

## 18 · Semantic equality and storage layout are different checks

Arrays can have the same values while using different memory layouts. A digest of a canonical contiguous representation can make their value comparison independent of that layout. A submission-level semantic digest needs more context than the numeric matrix bytes alone.

```sh
python3 tools/experiments.py --lesson 18 --seed 7
```

Why do C-order and Fortran-order versions get the same canonical value digest?

```json
{
  "c_layout": true,
  "f_layout": true,
  "semantic_digest_equal": true,
  "warning": "A real semantic hash must also include shape, gene order, cell order and coordinates."
}
```

The demonstration converts both arrays to the same dtype and contiguous order before hashing. That canonicalization removes the layout difference. It intentionally does not implement a full AnnData semantic hash.

### Try another case

Swap the two gene columns. Explain why a value digest and a gene-labeled semantic digest must be considered separately.

### Limits

A production digest must also define shape, gene order, cell order, coordinates, sparse duplicate handling, endianness and missing-value behavior. File hashes remain useful for exact artifact identity.

<a id="lesson-19"></a>

## 19 · An unmeasured gene is different from a measured zero

Zero expression and absence from a measurement panel carry different information. Zero-filling an absent gene makes a rectangular matrix but can hide that distinction. An explicit measurement-status mask retains what was observed, even when the downstream submission contract eventually requires a fixed panel.

```sh
python3 tools/experiments.py --lesson 19 --seed 7
```

What information disappears when the absent gene is silently filled with zero?

```json
{
  "measured_zero": {
    "gene": "G",
    "measured": true,
    "value": 0
  },
  "absent_panel_gene": {
    "gene": "G",
    "measured": false,
    "value": null
  },
  "zero_fill_cannot_preserve_measurement_status": true
}
```

The two records differ in whether measurement occurred. The numeric zero alone cannot distinguish absence of detected molecules from absence of measurement. The example keeps a boolean measured field and null for the unmeasured value.

### Try another case

Add a third record whose value is missing because of a processing failure. Design metadata that distinguishes all three cases.

### Limits

A mask does not decide how to impute or whether a source is eligible. Do not silently claim that imputed columns were experimentally measured.

<a id="lesson-20"></a>

## 20 · Gene-gene structure and spatial structure answer different questions

A gene-pair functional can remain unchanged when entire cell rows are permuted. If coordinates stay fixed, that same permutation changes which expression states are neighbours. An unchanged expression-only structural summary therefore does not establish preserved spatial organization.

```sh
python3 tools/experiments.py --lesson 20 --seed 7
```

Which summary is invariant to a common permutation of the expression rows?

```json
{
  "gene_pair_functional_before": 0.9446099464524159,
  "gene_pair_functional_after": 0.9446099464524159,
  "sequence_neighbor_distance_before": 2.1422813806369296,
  "sequence_neighbor_distance_after": 2.1619532929742107,
  "lesson": "Gene-gene structure and spatial structure answer different questions."
}
```

The mean gene-pair difference is unchanged because its rowwise values are only reordered. The distance between consecutive expression rows generally changes. Consecutive indices represent a deliberately simple fixed line neighbourhood in this demonstration.

### Try another case

Permute the coordinates with the expression rows. Explain why the cell-to-position relationship is then preserved.

### Limits

The line-neighbour summary is not the official three-dimensional neighbourhood metric. Use the real scorer and known released coordinates for an actual spatial benchmark.
