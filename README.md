# Treasury Rate Forecasts

Horizon-by-horizon AR(1) forecasting and out-of-sample evaluation for the 10-year US Treasury yield.

## About this project

The data is the Federal Reserve's zero-coupon yield curve, pulled and declared by [`backofficedev/us_treasury_curve`](https://github.com/backofficedev/us-treasury-curve) (`fed_yield_curve`). This pipeline does not pull it again; it declares the dependency in `chartbook.toml`:

```toml
[dependencies]
"backofficedev/us_treasury_curve" = {}

[models.rate_forecast]
path = "./_models/rate_forecast.json"
depends_on = ["us_treasury_curve:dataframe/fed_yield_curve"]
```

and loads the pinned snapshot in Python:

```python
from chartbook import data

curve = data.load("us_treasury_curve:fed_yield_curve", format="pandas")
```

## Quick Start

Build and snapshot `us-treasury-curve` first:

```bash
cd ../us-treasury-curve
uv run chartbook run
uv run chartbook snapshot
```

Then build and snapshot this pipeline (on the first run, `chartbook run` prompts once to trust the folder, pins `us_treasury_curve` in `chartbook.lock`, and runs `uv run doit`):

```bash
cd ../treasury-rate-forecasts
uv run chartbook run
uv run chartbook snapshot
```

If `chartbook` is already installed in your shell, you can omit `uv run`.

## Updating the upstream pin

If `us-treasury-curve` publishes a new snapshot, this model stays on its pinned copy until you move the pin and rebuild:

```bash
uv run chartbook lock inputs --update
uv run chartbook run
```

## Outputs for downstream papers

`src/evaluate_forecasts.py` fits the AR(1) model at 1, 5, and 20 trading days against a no-change benchmark and writes:

- `table/forecast_eval`: `_output/forecast_eval.tex` (with `\cbcheck` citations) and `tables/forecast_eval.toml` (committed).
- `claim/forecast_vs_random_walk`: `claims/forecast_vs_random_walk.toml` (committed).

[`backofficedev/us-rates-outlook`](https://github.com/backofficedev/us-rates-outlook) cites both from git using `mode = "results"`.

## A note on `chartbook.lock`

In your own project, **commit `chartbook.lock`** so collaborators can see which upstream snapshot the build used. This tutorial repo git-ignores it because `us_treasury_curve` pulls live data whose bytes differ on each build.
