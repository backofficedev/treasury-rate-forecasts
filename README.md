# Treasury Rate Forecasts

Simple forecasts of the 10-year US Treasury yield, tested out of sample. It shows how one ChartBook pipeline reads another one's data.

## Quickstart

You need git and [uv](https://docs.astral.sh/uv/). This repo reads the snapshot of `us-treasury-curve`, so build that one first.

```bash
git clone https://github.com/backofficedev/us-treasury-curve.git
cd us-treasury-curve
uv run chartbook run
uv run chartbook snapshot
cd ..

git clone https://github.com/backofficedev/treasury-rate-forecasts.git
cd treasury-rate-forecasts
uv run chartbook run
uv run pytest
```

This takes a few minutes, mostly the first `chartbook run`. Each folder asks once whether you trust it, and the first snapshot asks to create a catalog: answer yes to both. To see what was built, run `uv run chartbook docs open`.

## What it builds

| Asset | What it is |
|---|---|
| `model/rate_forecast` | An AR(1): tomorrow's 10-year yield from today's |
| `table/forecast_eval` | AR(1) forecast errors against no change, 1, 5 and 20 trading days ahead |
| `claim/forecast_vs_random_walk` | The main numbers of that table, for a paper to cite |
| `table/diebold_li` | Two forecasts from a published paper, repeated on this data |

## How it reads the other pipeline

`chartbook.toml` names the pipeline and the dataframe:

```toml
[dependencies]
"backofficedev/us_treasury_curve" = {}

[models.rate_forecast]
depends_on = ["us_treasury_curve:dataframe/fed_yield_curve"]
```

Python then loads it by name:

```python
from chartbook import data

curve = data.load("us_treasury_curve:fed_yield_curve", format="pandas")
```

The first run pins the newest snapshot in `chartbook.lock`. The pin moves only when you run `uv run chartbook lock inputs --update`. Commit `chartbook.lock` in your own project; only this tutorial leaves it out of git.

## Compared with published numbers

RMSE of forecasts of the 10-year yield, January 1994 to December 2000, in percentage points:

| Forecast | Months ahead | Published | This repo |
|---|---|---|---|
| Random walk | 1 | 0.254 | 0.245 |
| Random walk | 6 | 0.758 | 0.740 |
| Random walk | 12 | 1.052 | 1.016 |
| AR(1) | 1 | 0.258 | 0.247 |
| AR(1) | 6 | 0.755 | 0.737 |
| AR(1) | 12 | 1.030 | 1.090 (does not match) |

The paper uses unsmoothed Fama-Bliss yields and we use the Fed's smoothed curve, so the match is approximate. `src/test_compare_diebold_li.py` checks these and the paper's other statistics: 27 of 30 match within its limits.

The other three are the mean, standard deviation and RMSE of the 12-month AR(1). The mean error is the furthest off: -0.603 published, -0.810 here. We do not know why. pytest reports these three as `xfailed`.

Source: F. X. Diebold and C. Li, "Forecasting the term structure of government bond yields", *Journal of Econometrics* 130 (2006), 337-364. Numbers read in Tables 4 to 6 of the [2002 working paper](https://economics.sas.upenn.edu/sites/default/files/filevault/working-papers/02-026.pdf).

## The tutorial

Four small repositories that show how ChartBook projects fit together:

- [us-macro-indicators](https://github.com/backofficedev/us-macro-indicators): charts and notebooks from FRED. It stands alone.
- [us-treasury-curve](https://github.com/backofficedev/us-treasury-curve): the Treasury yield curve and short-term funding rates.
- [treasury-rate-forecasts](https://github.com/backofficedev/treasury-rate-forecasts) (this repo): forecasts of the 10-year yield, made from the snapshot of `us-treasury-curve`.
- [us-rates-outlook](https://github.com/backofficedev/us-rates-outlook): a paper that cites the committed results of `us-treasury-curve` and `treasury-rate-forecasts`.

To go through all four, see [Explore a Catalog](https://backofficedev.github.io/chartbook/tutorials/explore-a-catalog.html).
