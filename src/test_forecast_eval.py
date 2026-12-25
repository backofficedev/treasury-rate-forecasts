"""Compute the forecast errors again, another way, and check the committed results."""

import numpy as np
import pytest

from chartbook import claims, data, tables
from chartbook.env import get_project_root

HORIZONS = (1, 5, 20)
# The table is rounded to 0.01 basis points, so half of that, and a little for floating point
ROUNDING = 0.0051


@pytest.fixture(scope="module")
def rate():
    """The pinned 10-year yield, in basis points."""
    if not (get_project_root() / "chartbook.lock").exists():
        pytest.fail("Nothing is pinned yet. Run `uv run chartbook run` first.")
    curve = data.load("us_treasury_curve:fed_yield_curve", format="pandas")
    if "Date" in curve.columns:
        curve = curve.set_index("Date")
    return curve["SVENY10"].dropna().sort_index() * 100


def ours(ref):
    return tables.get(f"table/forecast_eval#{ref}").value


@pytest.mark.parametrize("h", HORIZONS)
def test_random_walk(rate, h):
    """No change: the error is the h-day change in the yield, over the last 20% of the sample."""
    errors = rate.diff(h).iloc[int(len(rate) * 0.8) + h :]
    assert tables.get(f"table/forecast_eval#h{h}/rmse").n == len(errors)
    assert ours(f"h{h}/rmse_rw") == pytest.approx((errors**2).mean() ** 0.5, abs=ROUNDING)
    assert ours(f"h{h}/mae_rw") == pytest.approx(errors.abs().mean(), abs=ROUNDING)


@pytest.mark.parametrize("h", HORIZONS)
def test_ar1(rate, h):
    """The line comes from the textbook formulas, slope = cov(x, y) / var(x), on the first 80%."""
    split = int(len(rate) * 0.8)
    later = rate.shift(-h)
    x, y = rate.iloc[: split - h], later.iloc[: split - h]
    slope = x.cov(y) / x.var()
    intercept = y.mean() - slope * x.mean()
    errors = (later - intercept - slope * rate).iloc[split:-h]
    assert ours(f"h{h}/slope") == pytest.approx(slope, abs=0.000051)  # rounded to 4 decimals
    assert ours(f"h{h}/rmse") == pytest.approx(np.sqrt((errors**2).mean()), abs=ROUNDING)


def test_claim_repeats_the_table(rate):
    claim = claims.load("forecast_vs_random_walk")
    for h in (1, 20):
        assert claim[f"rmse_{h}d"].value == ours(f"h{h}/rmse")
        assert claim[f"rmse_rw_{h}d"].value == ours(f"h{h}/rmse_rw")
    assert str(claim["test_start"].value) == str(rate.index[int(len(rate) * 0.8)].date())
    assert str(claim["test_end"].value) == str(rate.index[-1].date())
