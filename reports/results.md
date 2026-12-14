# Synthetic campaign · Expand

24,000 people. Minimum 6,745 per arm. Allocation test p = 0.100.

Effects are treatment minus control. Conversion and visit are proportions. Spend is per assigned customer.

| Outcome | Estimate and interval |
| --- | --- |
| raw | +0.010 [+0.005, +0.015] |
| adjusted | +0.010 [+0.005, +0.015] |
| visit | +0.023 [+0.011, +0.034] |
| spend | +0.555 [+0.172, +0.939] |

CUPED outcome variance reduction 1.72%. Primary intervals are 95%. Guardrail intervals are 97.5%.

## Exploratory conversion lift by prior spend

- Under 150 (11,934 people) +0.012 [+0.006, +0.018]
- 150 and up (12,066 people) +0.008 [-0.001, +0.016]

![Propensity-weighted Qini curve](chart.png)

## Separate synthetic rollouts

- App change, true effect +0.80. Difference in differences +0.791 [+0.703, +0.879].
- Prior differential change -0.013 [-0.100, +0.073]. One quiet pre-period cannot prove parallel trends.
- Matching estimate 0.736 with 98.8% treated coverage.
- Geo intervention, true effect +1.50. Pre-period RMSE 0.077, average post-period gap 1.615.

| Standardized difference | Before | Matched |
| --- | ---: | ---: |
| Activity | 0.722 | -0.011 |
| Tenure | -0.375 | -0.022 |
