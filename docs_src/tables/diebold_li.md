**What it is.** Errors of two simple forecasts of the 10-year zero-coupon yield, 1, 6 and 12 months ahead: the random walk (no change) and an AR(1) on the yield level. It repeats two benchmarks of Diebold and Li, "Forecasting the term structure of government bond yields", *Journal of Econometrics* 130 (2006), 337-364.

| Forecast | Months ahead | Mean, published | Mean, here | RMSE, published | RMSE, here |
|---|---|---|---|---|---|
| Random walk | 1 | -0.011 | -0.009 | 0.254 | 0.245 |
| Random walk | 6 | -0.020 | -0.006 | 0.758 | 0.740 |
| Random walk | 12 | -0.033 | -0.013 | 1.052 | 1.016 |
| AR(1) | 1 | -0.054 | -0.044 | 0.258 | 0.247 |
| AR(1) | 6 | -0.286 | -0.309 | 0.755 | 0.737 |
| AR(1) | 12 | -0.603 | -0.810 | 1.030 | 1.090 |

**How it is made.** The yields are month-end values. The months forecast are January 1994 to December 2000, 84 at every horizon. For each one, the AR(1) is fitted again on the data from January 1985 to the month the forecast is made, by regressing the yield on its value 1, 6 or 12 months before. An error is the actual yield less the forecast.

**How to read it.** `mean`, `sd` and `rmse` are in percentage points. `rho6` is the autocorrelation of the errors at 6 months.

**Limits.** The paper uses unsmoothed Fama-Bliss yields and this table uses the Fed's smoothed curve, so the match is approximate. The mean, standard deviation and RMSE of the 12-month AR(1) do not match the paper, and we do not know why. `src/test_compare_diebold_li.py` holds the published numbers and the comparison.

**Where the numbers live.** `tables/diebold_li.toml`, committed in git, written by `src/compare_diebold_li.py`.
