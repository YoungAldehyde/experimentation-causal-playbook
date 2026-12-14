# Decision contract

Randomize people equally and analyze by assignment. Plan around 4% conversion and a one percentage point minimum detectable increase, two-sided 5% significance and 80% power. These are illustrative planning assumptions even when using the historical file. Stop on a sample ratio mismatch p-value below 0.01 or when either arm misses the target sample.

Expand only if raw conversion gains at least one point and its two-sided 95% lower bound exceeds zero. Also require lower bounds above -2 percentage points for visit rate and -0.50 currency units per customer for spend. Use Bonferroni-adjusted 97.5% intervals for these two guardrails. Normal approximations can be fragile for rare conversions and heavy-tailed purchases. Validate important decisions with a randomization check or bootstrap.

A pooled slope removes the linear association with centered prior spending. Report the adjusted effect as sensitivity analysis. Keep the raw metric primary. The variance diagnostic refers to individual outcomes. The treatment and control models score a held-out 40% of people. Each ranked prefix adds treated purchases weighted by two and subtracts control purchases weighted by two. Do not choose a targeting cutoff on this same sample.

## When randomization is unavailable

- Compare within-person changes across rollout groups. Rule out simultaneous campaigns and inspect the prior differential change.
- Fit the log odds of treatment from two observed covariates. Match with replacement within 0.2 standard deviations of the log odds. Inspect standardized differences using the original pooled spread. The estimate concerns matched treated people. Unobserved selection remains possible.
- Fit nonnegative donor weights summing to one over 20 weeks. Keep the next ten weeks for the effect estimate. Check fit, contamination and placebo gaps before interpreting a real rollout. This toy example reports a point estimate only.
