"""Compare `tables/diebold_li.toml` with the published numbers.

Source: Francis X. Diebold and Canlin Li, "Forecasting the term structure of
government bond yields", Journal of Econometrics 130 (2006), 337-364. The
numbers below were read in the working paper version, PIER Working Paper
02-026 (August 2002), and may differ from the journal's:
https://economics.sas.upenn.edu/sites/default/files/filevault/working-papers/02-026.pdf
They are the "10 years" rows of Table 4 (1 month ahead, PDF pages 29-30),
Table 5 (6 months, PDF pages 31-32) and Table 6 (12 months, PDF pages 33-34),
from the panels "Random Walk" and "Univariate AR(1)s on Yield Levels".
"""

import pytest

from chartbook import tables

# Forecast errors in percentage points: mean, std. dev., RMSE, and two autocorrelations
PUBLISHED = {
    "random_walk_1m": {"mean": -0.011, "sd": 0.254, "rmse": 0.254, "rho1": 0.215, "rho12": -0.145},
    "random_walk_6m": {"mean": -0.020, "sd": 0.758, "rmse": 0.758, "rho6": 0.019, "rho18": -0.271},
    "random_walk_12m": {"mean": -0.033, "sd": 1.051, "rmse": 1.052, "rho12": -0.508, "rho24": 0.069},
    "ar1_1m": {"mean": -0.054, "sd": 0.252, "rmse": 0.258, "rho1": 0.224, "rho12": -0.144},
    "ar1_6m": {"mean": -0.286, "sd": 0.699, "rmse": 0.755, "rho6": 0.073, "rho18": -0.278},
    "ar1_12m": {"mean": -0.603, "sd": 0.835, "rmse": 1.030, "rho12": -0.431, "rho24": 0.020},
}

# The paper uses unsmoothed Fama-Bliss yields; we use the Fed's smoothed curve.
# The two differ by some basis points that change from month to month. Noise of
# 5 to 10 basis points added to our yields raises the 1-month std. dev. by 4% to
# 15% and moves the means by up to about 0.02. The limits below stay at the low
# end of that. They still catch yields in basis points, monthly averages in place
# of month-end values, and forecasts counted from the month they are made in.
TOLERANCE = {"mean": 0.03, "sd": 0.05, "rmse": 0.05, "rho": 0.04}
RELATIVE = {"sd", "rmse"}  # as a share of the published number; the others are absolute

# These three do not match, and we do not widen the limits to hide it. The
# 12-month AR(1) is fitted on few independent years, so it moves a lot with the
# sample: starting it six months earlier or later moves our mean error from
# -0.81 to -0.66 or -0.68. We have not established the exact cause.
NOT_MATCHED = {("ar1_12m", "mean"), ("ar1_12m", "sd"), ("ar1_12m", "rmse")}
KNOWN_MISS = pytest.mark.xfail(reason="the 12-month AR(1) does not match the paper", raises=AssertionError, strict=True)

CASES = [
    pytest.param(
        row,
        stat,
        id=f"{row}-{stat}",
        marks=KNOWN_MISS if (row, stat) in NOT_MATCHED else (),
    )
    for row, stats in PUBLISHED.items()
    for stat in stats
]


@pytest.mark.parametrize(("row", "stat"), CASES)
def test_matches_the_paper(row, stat):
    published = PUBLISHED[row][stat]
    ours = tables.get(f"table/diebold_li#{row}/{stat}").value
    kind = "rho" if stat.startswith("rho") else stat
    limit = TOLERANCE[kind] * (abs(published) if kind in RELATIVE else 1)
    assert abs(ours - published) <= limit, f"{row} {stat}: {ours} here, {published} in the paper"


def test_same_number_of_forecasts():
    """1994:1 to 2000:12 is 84 months."""
    for row in PUBLISHED:
        assert tables.get(f"table/diebold_li#{row}/mean").n == 84
