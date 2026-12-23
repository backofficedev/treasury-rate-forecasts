Treasury Rate Forecasts
=======================

## About this project

Horizon-by-horizon AR(1) forecasting and out-of-sample evaluation for the 10-year US Treasury yield.

The data is the Federal Reserve's zero-coupon yield curve. The `us-treasury-curve` repository (`backofficedev/us_treasury_curve`) pulls it and declares it as the dataframe `fed_yield_curve`. This pipeline does not pull it again. It says that it depends on that pipeline, in `chartbook.toml`:

```toml
[dependencies]
"backofficedev/us_treasury_curve" = { git = "https://github.com/backofficedev/us-treasury-curve" }

[models.rate_forecast]
path = "./_models/rate_forecast.json"
depends_on = ["us_treasury_curve:dataframe/fed_yield_curve"]
```

and its training script asks for the dataframe by name:

```python
from chartbook import data

curve = data.load("us_treasury_curve:fed_yield_curve", format="pandas")
```

## Quick Start

Build `us-treasury-curve` first, in its own folder, and declare the build ready:

```bash
cd ../us-treasury-curve
chartbook run
chartbook snapshot     # copy what it built into the store, labelled with the commit
```

Then, here:

```bash
chartbook run
```

That one command does two things, in order:

1. Pins `us_treasury_curve`'s snapshot, and writes `chartbook.lock`.
2. Builds this pipeline: trains the model on the pinned copy, and builds the site.

"Builds" means it runs the `build` script this pipeline names in its `chartbook.toml`:

```toml
[scripts]
build = "doit"
```

`chartbook run` does not build `us_treasury_curve`, and does not read its folder. That folder is somebody's work. This pipeline reads the snapshot.

The same by hand:

```bash
chartbook lock inputs      # pin us_treasury_curve's snapshot; writes chartbook.lock
doit                       # train the model on the pinned copy, and build the site
```

`doit` runs `chartbook lock inputs` itself, so the second command alone is enough.

## What a snapshot and a pin do here

`chartbook snapshot`, run in `us-treasury-curve`, copies what it has built into the store (`~/.chartbook/store/` by default) and labels it with the commit `us-treasury-curve` is at. It needs everything in that folder to be committed.

`chartbook lock inputs`, run here, writes the hash of each of those files to `chartbook.lock`, with the commit. From then on, `data.load("us_treasury_curve:fed_yield_curve")` reads that copy, not `../us-treasury-curve/_data/`.

So if `us-treasury-curve` is rebuilt tomorrow with a newer download, this model is **not** retrained on it. Nothing here is even told, until `us-treasury-curve`'s owner runs `chartbook snapshot` again. After that, `chartbook lock inputs` says so, and still does not move:

```console
$ chartbook lock inputs
backofficedev/us_treasury_curve: 12 already pinned, 1 changed upstream since it was pinned
  changed upstream: backofficedev/us_treasury_curve:fed_yield_curve
chartbook.lock is unchanged.
1 pinned asset(s) have changed upstream. `chartbook lock inputs --update` moves the pins.
```

`chartbook run` says the same: it never moves a pin.

To train on the newer snapshot, move the pin and build again:

```bash
chartbook lock inputs --update
doit
```

`doit` retrains exactly when `chartbook.lock` changes, because the lockfile is the training task's dependency.

## A table and a claim, for others to cite

`src/evaluate_forecasts.py` fits the same kind of line at 1, 5 and 20 trading days and compares its out-of-sample errors with those of no change. It writes:

- the table `forecast_eval`: `_output/forecast_eval.tex`, built, and its numbers in `tables/forecast_eval.toml`, committed. Each number in the `.tex` is a `\cbcheck` of that file, which `chartbook run --check` checks.
- the claim `forecast_vs_random_walk`: `claims/forecast_vs_random_walk.toml`, committed.

`../us-rates-outlook` cites both, from git, with `mode = "results"`. When new data moves these numbers, the files change, and git shows the new numbers in a diff. Commit them before `chartbook snapshot`.

## A note on `chartbook.lock`

In your own project, **commit `chartbook.lock`**. It is what records which data the project was built against, and a change to it should show up in a diff.

This tutorial repo git-ignores it because its upstream, `us_treasury_curve`, pulls live data, so the bytes differ on every build and a committed lockfile would name data nobody could get back.
