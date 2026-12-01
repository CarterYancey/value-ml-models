"""The benchmark's expense ratio (decision 84)."""

import pandas as pd
import pytest

from portfolio.prices import expensed_benchmark_source

START = pd.Timestamp("2016-01-01")


def test_expensed_benchmark_drags_by_the_yearly_rate():
    class Panel:
        benchmark_name = "SPY"
        benchmark = pd.Series(
            [100.0, 100.0],
            index=pd.DatetimeIndex([START, START + pd.Timedelta(days=365.25)]),
        )

    source = expensed_benchmark_source(Panel(), 100.0)  # 1% a year
    later = START + pd.Timedelta(days=366)
    price, _ = source.asof("SPY", later, 1)
    assert price == pytest.approx(99.0, rel=1e-4)
    bare = expensed_benchmark_source(Panel(), 0.0)
    assert bare.asof("SPY", START, 0)[0] == pytest.approx(100.0)
