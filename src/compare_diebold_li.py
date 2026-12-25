"""Repeat a published forecasting exercise on this pipeline's data.

Diebold and Li, "Forecasting the term structure of government bond yields",
Journal of Econometrics 130 (2006), 337-364, forecast zero-coupon yields 1, 6
and 12 months ahead. This script computes two of their benchmarks for the
10-year yield:

- the random walk: the yield h months ahead is forecast to be today's;
- the AR(1) on the yield level: the yield h months ahead is forecast by the
  fitted line y[t+h] = c + g * y[t], fitted again each month on the data from
  1985:1 to the month the forecast is made.

It writes the numbers to `tables/diebold_li.toml` (committed in git).
`src/test_compare_diebold_li.py` compares them with the paper's.

The paper says the forecasts run from 1994:1 through 2000:12. We read those as
the months being forecast: 84 errors at every horizon. Reading them as the
months the forecasts are made in fits the paper's random walk rows much worse.
"""

import numpy as np
import pandas as pd

from chartbook import data, tables

COLUMN = "SVENY10"  # the 10-year zero-coupon yield, continuously compounded, in percent
SAMPLE_START = "1985-01"
FORECAST_MONTHS = pd.period_range("1994-01", "2000-12", freq="M")
#: Horizon in months, and the two lags of the autocorrelations the paper reports for it
HORIZONS = {1: (1, 12), 6: (6, 18), 12: (12, 24)}


def month_end(daily):
    """The last yield of each month, indexed by month."""
    return daily.groupby(daily.index.to_period("M")).last()


def random_walk(history, h):
    return history.iloc[-1]


def ar1(history, h):
    """Regress the yield on its value h months before, and forecast from the last month."""
    y = history.to_numpy()
    slope, intercept = np.polyfit(y[:-h], y[h:], 1)
    return intercept + slope * y[-1]


def forecast_errors(monthly, forecast, h):
    """Actual less forecast, in percentage points, for each month in FORECAST_MONTHS."""
    return np.array([monthly[month] - forecast(monthly[SAMPLE_START : month - h], h) for month in FORECAST_MONTHS])


def autocorrelation(errors, lag):
    e = errors - errors.mean()
    return (e[lag:] @ e[:-lag]) / (e @ e)


def summary(errors, lags):
    """The five statistics in the paper's tables."""
    return {
        "mean": tables.val(round(float(errors.mean()), 3), unit="pp", n=len(errors)),
        # Divided by n, not n - 1: only so do the paper's mean, std. dev. and RMSE agree with each other
        "sd": tables.val(round(float(errors.std()), 3), unit="pp"),
        "rmse": tables.val(round(float(np.sqrt(np.mean(errors**2))), 3), unit="pp"),
        **{f"rho{lag}": round(float(autocorrelation(errors, lag)), 3) for lag in lags},
    }


if __name__ == "__main__":
    curve = data.load("us_treasury_curve:fed_yield_curve", format="pandas")
    if "Date" in curve.columns:  # pandas reads the date back as the index
        curve = curve.set_index("Date")
    monthly = month_end(curve[COLUMN].dropna().sort_index())

    results = {
        f"{name}_{h}m": summary(forecast_errors(monthly, forecast, h), lags)
        for name, forecast in (("random_walk", random_walk), ("ar1", ar1))
        for h, lags in HORIZONS.items()
    }
    tables.write("diebold_li", results)
    print(f"Wrote {tables.data_path('diebold_li')}")
