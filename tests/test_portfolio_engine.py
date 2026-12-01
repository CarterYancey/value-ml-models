"""Engine accounting on hand-built prices: one starting sum, costs inside
the return, delisting liquidation, what `hold_top_k` sells and keeps, and
the CAGR, drawdown, per-year and per-period metrics."""

import pandas as pd
import pytest

from portfolio.engine import SimulationResult, run_simulation
from portfolio.prices import SeriesPriceSource
from portfolio.report import (
    cagr,
    entry_buys,
    headline_table,
    max_drawdown,
    period_table,
    yearly_table,
)
from portfolio.strategy import BuyAndHoldTopK, HoldTopK, SellBelowCriteria

D1, D2, D3 = (
    pd.Timestamp("2016-01-04"),
    pd.Timestamp("2016-02-01"),
    pd.Timestamp("2016-03-01"),
)

_NO_REVIEW = pd.DataFrame(columns=["passes_sell", "sell_reason"])


def _series(values: dict) -> pd.Series:
    return pd.Series(
        list(values.values()), index=pd.DatetimeIndex(list(values.keys()))
    )


def _frame(prices: dict, **columns) -> pd.DataFrame:
    """Candidates in score order, `{asset: price}`."""
    n = len(prices)
    return pd.DataFrame(
        {
            "asset": list(prices),
            "ticker": list(prices),
            "combined_score": [1.0 - 0.1 * i for i in range(n)],
            "price": list(prices.values()),
            **columns,
        }
    )


def _feed(by_date: dict):
    """candidates_fn serving `{date: {asset: price}}`."""
    return lambda when, held: (_frame(by_date[when]), _NO_REVIEW, {})


def _run(by_date, strategy, dates=(D1, D2, D3), prices=None, **kwargs):
    prices = prices or {}
    if not prices:
        for when, assets in by_date.items():
            for asset, price in assets.items():
                prices.setdefault(asset, {})[when] = price
    return run_simulation(
        dates=list(dates),
        rebalance_dates=set(by_date),
        initial_cash=1000.0,
        price_source=SeriesPriceSource(
            {a: _series(p) for a, p in prices.items()}
        ),
        strategy=strategy,
        candidates_fn=_feed(by_date),
        delist_after_days=kwargs.pop("delist_after_days", 400),
        cost_bps=kwargs.pop("cost_bps", 0.0),
        **kwargs,
    )


def test_hand_checked_accounting_whole_shares_with_costs():
    result = _run(
        {D1: {"A": 10.0}},
        BuyAndHoldTopK(top_k=1, weighting="equal"),
        prices={"A": {D1: 10.0, D2: 10.0, D3: 20.0}},
        cost_bps=100.0,  # 1% per side
    )
    m = result.monthly.set_index("date")
    # D1: 1000 at price 10 + 1% -> floor(1000/10.10) = 99 shares,
    # gross 990, cost 9.90, cash 0.10
    assert m.loc[D1, "cash"] == pytest.approx(0.10)
    assert m.loc[D1, "total_value"] == pytest.approx(990.10)
    assert m.loc[D1, "index"] == pytest.approx(1.0)  # before the trades
    assert m.loc[D1, "costs"] == pytest.approx(9.90)
    # the entry cost is in the first period's return
    assert m.loc[D2, "return"] == pytest.approx(990.10 / 1000.0 - 1.0)
    assert m.loc[D3, "total_value"] == pytest.approx(1980.10)
    assert m.loc[D3, "return"] == pytest.approx(1980.10 / 990.10 - 1.0)
    assert result.initial_cash == 1000.0
    assert result.total_costs == pytest.approx(9.90)
    assert result.final_value == pytest.approx(1980.10)
    # the index is the whole run: final value over the starting sum
    assert m.loc[D3, "index"] == pytest.approx(result.final_value / 1000.0)
    assert list(result.trades["reason"]) == ["enter"]


def test_the_last_date_never_trades():
    """A purchase on the last valuation date could only pay a cost, and
    would make the final value differ from the index."""
    result = _run(
        {D1: {"A": 10.0}, D2: {"B": 10.0}},
        HoldTopK(top_k=1, weighting="equal"),
        dates=(D1, D2),
        prices={"A": {D1: 10.0, D2: 11.0}, "B": {D2: 10.0}},
        cost_bps=100.0,
    )
    assert set(result.trades["date"]) == {D1}
    assert result.monthly["index"].iloc[-1] == pytest.approx(
        result.final_value / 1000.0
    )


def test_fractional_shares_spend_the_full_budget():
    result = _run(
        {D1: {"A": 10.0}},
        BuyAndHoldTopK(top_k=1, weighting="equal"),
        dates=(D1, D2),
        prices={"A": {D1: 10.0, D2: 10.0}},
        cost_bps=100.0,
        fractional_shares=True,
    )
    m = result.monthly.set_index("date")
    assert m.loc[D1, "cash"] == pytest.approx(0.0)
    assert m.loc[D1, "total_value"] == pytest.approx(1000.0 / 1.01)


def test_delisting_liquidates_at_final_print():
    dates = [
        pd.Timestamp(d)
        for d in ("2016-01-04", "2016-02-01", "2016-03-01",
                  "2016-04-01", "2016-05-02", "2016-06-01")
    ]
    result = _run(
        {dates[0]: {"A": 10.0}},
        BuyAndHoldTopK(top_k=1, weighting="equal"),
        dates=dates,
        prices={
            "A": {
                dates[0]: 10.0,
                dates[1]: 10.0,
                dates[2]: 10.0,
                pd.Timestamp("2016-03-31"): 8.0,  # last print, then silence
            }
        },
        delist_after_days=30,
    )
    m = result.monthly.set_index("date")
    # 2016-04-01: last print 1 day old -> still held, marked at 8
    assert m.loc[dates[3], "holdings_value"] == pytest.approx(800.0)
    # 2016-05-02: 32 days of silence -> liquidated at the final print
    assert m.loc[dates[4], "n_held"] == 0
    assert m.loc[dates[4], "cash"] == pytest.approx(800.0)
    assert m.loc[dates[5], "total_value"] == pytest.approx(800.0)
    delisted = result.trades[result.trades["reason"] == "delisted"]
    assert len(delisted) == 1
    assert delisted.iloc[0]["price"] == pytest.approx(8.0)
    assert delisted.iloc[0]["cost_basis"] == pytest.approx(1000.0)
    assert delisted.iloc[0]["profit"] == pytest.approx(-200.0)


# --------------------------------------------------------------- hold_top_k


def test_hold_top_k_sells_only_what_left_and_buys_the_newcomer():
    result = _run(
        {D1: {"A": 10.0, "B": 10.0}, D2: {"A": 12.0, "C": 5.0}},
        HoldTopK(top_k=2, weighting="equal"),
        prices={
            "A": {D1: 10.0, D2: 12.0},
            "B": {D1: 10.0, D2: 11.0},
            "C": {D2: 5.0},
        },
    )
    trades = result.trades
    sells = trades[trades["side"] == "sell"]
    assert list(sells["asset"]) == ["B"]
    assert list(sells["reason"]) == ["left_top_k"]
    # A stayed in the list: not sold, not trimmed, not rebought, although
    # at 600 of 1150 it is above its half
    assert (trades["asset"] == "A").sum() == 1
    buy = trades[(trades["asset"] == "C")].iloc[0]
    assert buy["gross"] == pytest.approx(550.0)  # all that B paid
    assert buy["reason"] == "enter"


def test_hold_top_k_tops_up_only_with_cash_left_over():
    # A fell to 250 and B rose to 600 and left: C is bought to its half
    # of 850 (425, and whole shares at 5), the rest tops A up
    result = _run(
        {D1: {"A": 10.0, "B": 10.0}, D2: {"A": 5.0, "C": 5.0}},
        HoldTopK(top_k=2, weighting="equal"),
        prices={
            "A": {D1: 10.0, D2: 5.0},
            "B": {D1: 10.0, D2: 12.0},
            "C": {D2: 5.0},
        },
        fractional_shares=True,
    )
    bought = result.trades[
        (result.trades["side"] == "buy") & (result.trades["date"] == D2)
    ].set_index("asset")
    assert bought.loc["C", "gross"] == pytest.approx(425.0)
    assert bought.loc["A", "gross"] == pytest.approx(175.0)
    assert bought.loc["A", "reason"] == "top_up"
    # the tables that read the selection leave the top-up out
    assert list(entry_buys(result.trades)["asset"]) == ["A", "B", "C"]


def test_an_unchanged_list_trades_nothing():
    result = _run(
        {D1: {"A": 10.0, "B": 10.0}, D2: {"B": 15.0, "A": 10.0}},
        HoldTopK(top_k=2, weighting="equal"),
        prices={"A": {D1: 10.0, D2: 10.0}, "B": {D1: 10.0, D2: 15.0}},
        cost_bps=0.0,
    )
    assert set(result.trades["date"]) == {D1}


def test_the_group_cap_decides_what_left_the_list():
    strategy = HoldTopK(top_k=2, weighting="equal", max_per_group=1)
    candidates = _frame(
        {"A": 10.0, "B": 10.0, "C": 10.0}, group=["x", "x", "y"]
    )
    # B is second by score but the cap gives its place to C
    sells = strategy.sell_orders(
        D2, candidates, _NO_REVIEW, {"A": 5.0, "B": 5.0}
    )
    assert [o.asset for o in sells] == ["B"]


def test_a_thin_list_is_concentrated_and_an_empty_one_is_cash():
    """Without a position cap, fewer picks than K take the whole book;
    with none, everything is sold and the cash earns nothing."""
    prices = {"A": {D1: 10.0, D2: 10.0, D3: 30.0}}
    result = run_simulation(
        dates=[D1, D2, D3],
        rebalance_dates={D1, D2},
        initial_cash=1000.0,
        price_source=SeriesPriceSource({"A": _series(prices["A"])}),
        strategy=HoldTopK(top_k=5, weighting="equal"),
        candidates_fn=lambda when, held: (
            _frame({"A": 10.0}) if when == D1
            else pd.DataFrame(columns=["asset", "combined_score", "price"]),
            _NO_REVIEW,
            {},
        ),
        cost_bps=0.0,
        delist_after_days=400,
    )
    m = result.monthly.set_index("date")
    assert m.loc[D1, "holdings_value"] == pytest.approx(1000.0)
    assert m.loc[D2, "n_held"] == 0
    assert result.final_value == pytest.approx(1000.0)


def test_score_weighting_splits_cash_proportionally():
    candidates = _frame({"A": 10.0, "B": 5.0}, score_m1=[0.6, 0.2])
    candidates["combined_score"] = [0.6, 0.2]
    result = run_simulation(
        dates=[D1, D2],
        rebalance_dates={D1},
        initial_cash=1000.0,
        price_source=SeriesPriceSource(
            {"A": _series({D1: 10.0}), "B": _series({D1: 5.0})}
        ),
        strategy=HoldTopK(top_k=2, weighting="score"),
        candidates_fn=lambda when, held: (candidates, _NO_REVIEW, {}),
        cost_bps=0.0,
        delist_after_days=400,
    )
    buys = result.trades.set_index("asset")
    assert buys.loc["A", "gross"] == pytest.approx(750.0)  # 0.6 / 0.8
    assert buys.loc["B", "gross"] == pytest.approx(250.0)
    # per-model score columns are carried into the trade log
    assert buys.loc["A", "score_m1"] == pytest.approx(0.6)


def test_sell_below_criteria_sells_and_reinvests_same_month():
    """D1: buy A. D2: A fails the sell criteria -> sold; the proceeds
    buy B the same month."""

    def feed(when, held):
        if when == D1:
            return _frame({"A": 10.0}), _NO_REVIEW, {}
        review = pd.DataFrame(
            {"passes_sell": [False], "sell_reason": ["score_floor:m1"]},
            index=pd.Index(held, name="asset"),
        )
        return _frame({"B": 5.0}), review, {}

    result = run_simulation(
        dates=[D1, D2, D3],
        rebalance_dates={D1, D2},
        initial_cash=1000.0,
        price_source=SeriesPriceSource(
            {"A": _series({D1: 10.0, D2: 12.0}),
             "B": _series({D2: 5.0, D3: 5.0})}
        ),
        strategy=SellBelowCriteria(top_k=1, weighting="equal"),
        candidates_fn=feed,
        cost_bps=0.0,
        delist_after_days=400,
    )
    sell = result.trades[result.trades["side"] == "sell"].iloc[0]
    assert sell["asset"] == "A"
    assert sell["reason"] == "criteria:score_floor:m1"
    assert sell["profit"] == pytest.approx(200.0)
    buy = result.trades[result.trades["asset"] == "B"].iloc[0]
    assert buy["shares"] == 240  # 1200 at 5
    assert result.rebalance_log.set_index("date").loc[D2, "n_sold"] == 1


def test_sell_below_criteria_keeps_a_top_k_dropout():
    """The difference from `hold_top_k`: A drops out of the list but
    still passes the sell criteria, so it is held."""

    def feed(when, held):
        if when == D1:
            return _frame({"A": 10.0}), _NO_REVIEW, {}
        review = pd.DataFrame(
            {"passes_sell": [True], "sell_reason": [""]},
            index=pd.Index(held, name="asset"),
        )
        return _frame({"B": 5.0}), review, {}

    result = run_simulation(
        dates=[D1, D2, D3],
        rebalance_dates={D1, D2},
        initial_cash=1000.0,
        price_source=SeriesPriceSource(
            {"A": _series({D1: 10.0}), "B": _series({D2: 5.0})}
        ),
        strategy=SellBelowCriteria(top_k=1, weighting="equal"),
        candidates_fn=feed,
        cost_bps=0.0,
        delist_after_days=400,
    )
    assert (result.trades["side"] == "buy").all()
    assert set(result.trades["asset"]) == {"A"}  # no cash for B


# ------------------------------------------------------------------ metrics


def _result(dates, index) -> SimulationResult:
    index = pd.Series(index, dtype=float)
    monthly = pd.DataFrame(
        {
            "date": pd.to_datetime(dates),
            "return": index.pct_change(),
            "index": index,
            "cash": 0.0,
            "total_value": index * 1000.0,
        }
    )
    return SimulationResult(
        monthly=monthly, trades=pd.DataFrame(),
        rebalance_log=pd.DataFrame(), initial_cash=1000.0,
        total_costs=0.0, final_value=float(index.iloc[-1]) * 1000.0,
    )


def test_cagr_is_the_annual_growth_of_the_starting_sum():
    result = _result(["2016-01-01", "2017-01-01"], [1.0, 1.1])
    expected = 1.1 ** (365.25 / 366) - 1.0
    assert cagr(result.monthly) == pytest.approx(expected)
    assert cagr(result.monthly.head(1)) is None
    # a total loss is -100%, not an error
    assert cagr(_result(["2016-01-01", "2017-01-01"], [1.0, 0.0]).monthly) == -1.0


def test_max_drawdown():
    index = pd.Series([1.0, 1.2, 0.9, 1.5])
    assert max_drawdown(index) == pytest.approx(0.9 / 1.2 - 1.0)


def test_headline_has_one_return():
    table = headline_table(*[_result(["2020-01-01", "2021-01-01"], [1.0, 1.1])] * 2)
    assert list(table.columns) == [
        "leg", "initial_cash", "final_value", "cagr", "max_drawdown",
        "costs_paid",
    ]


def test_period_table_splits_the_run_where_the_judged_years_end():
    dates = ["2019-01-02", "2020-01-02", "2021-01-04", "2022-01-03"]
    table = period_table(
        _result(dates, [1.0, 1.2, 1.5, 0.75]),
        _result(dates, [1.0, 1.0, 1.0, 2.0]),
    ).set_index("key")
    assert list(table.index) == ["whole", "to_2020", "from_2021"]
    # the boundary valuation closes the first period and opens the second
    assert table.loc["to_2020", "cagr"] == pytest.approx(
        1.5 ** (365.25 / 733) - 1.0
    )
    assert table.loc["to_2020", "drawdown"] == 0.0
    assert table.loc["from_2021", "cagr"] == pytest.approx(
        0.5 ** (365.25 / 364) - 1.0
    )
    assert table.loc["from_2021", "drawdown"] == pytest.approx(-0.5)
    assert table.loc["from_2021", "benchmark_cagr"] > 0.9
    # runs on one side of the boundary have no row for the other
    early = _result(dates[:2], [1.0, 1.2])
    assert list(period_table(early, early)["key"]) == ["whole", "to_2020"]
    late = _result(dates[2:], [1.0, 1.2])
    assert list(period_table(late, late)["key"]) == ["whole", "from_2021"]


def test_yearly_table_counts_a_month_in_the_year_it_starts_in():
    """Valuations fall on the first trading day of each month, so the
    January row is December's return. The yearly table must put it in
    December's year: a table grouped on the row's own date would call
    1 December to 1 December a year."""
    dates = ["2021-12-01", "2022-01-03", "2022-02-01", "2022-12-01",
             "2023-01-03", "2023-01-20"]
    # December 2021 +10%, January 2022 -20%, February to November flat,
    # December 2022 +50%, January 2023 to the final valuation -10%
    returns = [0.0, 0.10, -0.20, 0.0, 0.50, -0.10]

    def result(scale):
        path = (1.0 + pd.Series(returns) * scale).cumprod()
        return _result(dates, path)

    table = yearly_table(result(1.0), result(0.5)).set_index("year")
    assert list(table.index) == ["2021", "2022 (rate-shock)", "2023"]
    assert table.loc["2021", "strategy"] == pytest.approx(0.10)
    row = table.loc["2022 (rate-shock)"]
    assert row["strategy"] == pytest.approx(0.8 * 1.5 - 1.0)
    assert row["benchmark"] == pytest.approx(0.9 * 1.25 - 1.0)
    assert row["excess"] == pytest.approx(0.8 * 1.5 - 0.9 * 1.25)
    assert table.loc["2023", "strategy"] == pytest.approx(-0.10)


# ------------------------------------------------------------ selling line


def _orders(strategy, candidates, positions, cash):
    sells = strategy.sell_orders(D2, candidates, _NO_REVIEW, dict(positions))
    gone = {o.asset for o in sells}
    left = {a: n for a, n in positions.items() if a not in gone}
    return gone, strategy.orders(D2, candidates, cash, left)


def test_a_wider_selling_line_keeps_a_holding_in_its_place():
    strategy = HoldTopK(2, "equal", sell_top_k=3)
    candidates = _frame({"A": 10.0, "B": 10.0, "C": 10.0, "D": 10.0})
    # C is third: below the buying line, inside the selling line. It is
    # kept and occupies a place, so only A is bought, not A and B
    gone, buys = _orders(strategy, candidates, {"C": 50.0, "D": 50.0}, 500.0)
    assert gone == {"D"}
    assert [(o.asset, o.reason) for o in buys] == [("A", "enter")]
    assert buys[0].cash_amount == pytest.approx(500.0)
    # a book already full buys nothing new and is not trimmed
    gone, buys = _orders(strategy, candidates, {"B": 50.0, "C": 50.0}, 0.0)
    assert gone == set() and buys == []


def test_the_selling_line_respects_the_cap_over_the_whole_book():
    strategy = HoldTopK(2, "equal", max_per_group=1, sell_top_k=3)
    candidates = _frame(
        {"A": 10.0, "B": 10.0, "C": 10.0, "D": 10.0},
        group=["x", "x", "x", "y"],
    )
    # holding B of group x fills that group: A, though best, is skipped
    gone, buys = _orders(strategy, candidates, {"B": 50.0}, 500.0)
    assert gone == set()
    assert [o.asset for o in buys] == ["D"]
    # D is fourth, below the line of three, but it is this month's second
    # pick under the cap: a stock the rule would buy is not sold
    gone, _ = _orders(strategy, candidates, {"D": 50.0}, 0.0)
    assert gone == set()


def test_the_selling_line_defaults_to_the_buying_line():
    candidates = _frame({"A": 10.0, "B": 10.0, "C": 10.0})
    gone, _ = _orders(HoldTopK(2, "equal"), candidates, {"C": 50.0}, 0.0)
    assert gone == {"C"}
