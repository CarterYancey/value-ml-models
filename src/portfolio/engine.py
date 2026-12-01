"""The portfolio simulation loop: dates, cash flows, execution, valuation.

Deliberately strategy- and signal-agnostic: the engine is handed a
trading calendar, a starting sum and optional deposits, a price source, a strategy, and a
`candidates_fn` that produces the scored candidate list for a rebalance
date. The benchmark leg runs through this same engine with a one-asset
candidate list, so strategy and benchmark are measured by *identical*
accounting — same money in, same valuation dates, same cost and
share mechanics.

Accounting conventions (all disclosed in reports):

- Execution at the trade date's adjusted close; **whole shares** by
  default (a buy order is a cash budget; the engine buys
  ⌊budget / (price · (1 + cost))⌋ shares and the remainder stays in
  cash for next month) — `fractional_shares=True` restores exact
  budget spending; no market impact beyond the flat per-side `cost_bps`
  charged on gross.
- `closeadj` is total-return adjusted, so a fixed share count implicitly
  reinvests dividends (the upstream label convention).
- A held position whose last print is older than `delist_after_days` at
  a valuation date is liquidated at its final print (the upstream
  delisting convention: the final price is what you got), cost applied;
  proceeds sit in cash until the next rebalance.
- Positions carry their cash cost basis (buy gross + buy costs), so
  every sell reports realized profit net of both sides' costs.
- Without deposits (the template of record, decision 87) one return
  describes the run: the final value over the starting sum, annualized,
  is the CAGR, and the last valuation date never trades, since a
  purchase on it could only pay a cost. With deposits (decision 91: the
  accounting of the old template, unchanged) every rebalance date
  receives one and trades, the last included.
- Each date's `return` is its value before that date's trades over the
  previous date's value before its trades plus its deposit, so a deposit
  is an external flow and a trade's cost falls in the period it opens.
  `index` chains the returns.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import math

import pandas as pd
from collections.abc import Callable

from portfolio.prices import SeriesPriceSource
from portfolio.strategy import Order


@dataclass
class Position:
    shares: float = 0.0
    #: cash spent acquiring the current shares: gross + buy costs
    cost_basis: float = 0.0
    ticker: str = ""


@dataclass
class SimulationResult:
    #: one row per valuation date: deposit, cash, holdings_value,
    #: total_value (after trades and costs), costs (paid this date),
    #: return (since the previous date, deposits excluded, None on the
    #: first), index (the returns chained from 1; without deposits, the
    #: value before this date's trades over the starting sum), n_held
    monthly: pd.DataFrame
    #: one row per executed order (buys and sells, forced liquidations
    #: included): ticker, shares, price, gross, cost; buys carry the
    #: combined and per-model scores; sells carry cost basis and
    #: realized profit (net of both sides' costs)
    trades: pd.DataFrame
    #: per-rebalance-date diagnostics from candidates_fn
    rebalance_log: pd.DataFrame
    initial_cash: float
    total_costs: float
    final_value: float
    #: every deposit after the starting sum
    total_deposits: float = 0.0
    #: (date, amount) of the money put in, negative, and the final value
    cashflows: list[tuple[pd.Timestamp, float]] = field(default_factory=list)

    @property
    def has_contributions(self) -> bool:
        return self.total_deposits > 0


def run_simulation(
    *,
    dates: list[pd.Timestamp],
    rebalance_dates: set[pd.Timestamp],
    initial_cash: float,
    price_source: SeriesPriceSource,
    strategy,
    candidates_fn: Callable,
    cost_bps: float,
    delist_after_days: int,
    fractional_shares: bool = False,
    deposit: float | Callable[[pd.Timestamp], float] = 0.0,
) -> SimulationResult:
    """Run one portfolio leg over `dates` (ascending valuation dates;
    those in `rebalance_dates` also trade, the last date only when there
    are deposits), starting from `initial_cash`. `deposit` is added on
    every rebalance date: a flat amount, or a callable of the date (see
    `deposit_schedule`).
    `candidates_fn(date, held_assets) -> (candidates, held_review,
    diagnostics)` supplies the scored, filtered, priced candidate frame
    (columns at least `asset`, `combined_score`, `price`; `ticker` and
    `score_*` columns are carried into the trade log when present) and a
    review of the held book against the sell criteria (asset-indexed,
    `passes_sell`/`sell_reason`; empty when the strategy never sells).
    Strategies exposing
    `sell_orders(date, candidates, held_review, positions)` have
    those sells executed before their buys, so proceeds join the month's
    investable cash."""
    cost_rate = float(cost_bps) / 10_000.0
    cash = float(initial_cash)
    positions: dict[object, Position] = {}

    monthly_rows: list[dict] = []
    trade_rows: list[dict] = []
    rebalance_rows: list[dict] = []
    total_costs = 0.0
    total_deposits = 0.0
    contributes = callable(deposit) or float(deposit) > 0
    cashflows: list[tuple[pd.Timestamp, float]] = []
    if dates and cash:
        cashflows.append((dates[0], -cash))
    prev_value: float | None = None
    index = 1.0

    for when in dates:
        costs_today = 0.0

        # 1. forced liquidation of positions whose series has gone stale
        for asset in [a for a, p in positions.items() if p.shares > 0]:
            if price_source.asof(asset, when, delist_after_days) is not None:
                continue
            position = positions[asset]
            final = price_source.final_print(asset)
            if final is None:  # never printed: worthless, remove
                price, print_date = 0.0, pd.NaT
            else:
                price, print_date = final
            gross = position.shares * price
            cost = gross * cost_rate
            proceeds = gross - cost
            trade_rows.append(
                {
                    "date": when,
                    "asset": asset,
                    "ticker": position.ticker,
                    "side": "sell",
                    "reason": "delisted",
                    "shares": position.shares,
                    "price": price,
                    "price_date": print_date,
                    "gross": gross,
                    "cost": cost,
                    "cost_basis": position.cost_basis,
                    "profit": proceeds - position.cost_basis,
                }
            )
            cash += proceeds
            total_costs += cost
            costs_today += cost
            del positions[asset]

        # 2. mark to market (every surviving position has a quote)
        holdings_value = 0.0
        for asset, position in positions.items():
            quote = price_source.asof(asset, when, delist_after_days)
            holdings_value += position.shares * quote[0]
        v_pre = cash + holdings_value

        # 3. return over the elapsed period
        period_return = None
        if prev_value is not None and prev_value > 0:
            period_return = v_pre / prev_value - 1.0
            index *= 1.0 + period_return

        # 4. deposit and rebalance
        flow = 0.0
        if when in rebalance_dates and (contributes or when != dates[-1]):
            if contributes:
                flow = float(deposit(when) if callable(deposit) else deposit)
                cash += flow
                total_deposits += flow
                cashflows.append((when, -flow))
            candidates, held_review, diagnostics = candidates_fn(
                when, list(positions)
            )
            cand_info = (
                candidates.set_index("asset")
                if not candidates.empty
                else pd.DataFrame()
            )

            n_bought = n_sold = 0

            def execute(order):
                nonlocal cash, holdings_value, total_costs, costs_today
                nonlocal n_bought, n_sold
                before = len(trade_rows)
                cash, holdings_value = _execute(
                    order, when, cost_rate, cash, holdings_value,
                    positions, cand_info, price_source,
                    delist_after_days, fractional_shares, trade_rows,
                )
                if len(trade_rows) > before:  # the order actually filled
                    total_costs += trade_rows[-1]["cost"]
                    costs_today += trade_rows[-1]["cost"]
                    if trade_rows[-1]["side"] == "buy":
                        n_bought += 1
                    else:
                        n_sold += 1

            # sells first: their proceeds are investable this month
            sell_fn = getattr(strategy, "sell_orders", None)
            n_orders = 0
            if sell_fn is not None:
                sells = sell_fn(
                    when, candidates, held_review,
                    {a: p.shares for a, p in positions.items()},
                )
                n_orders += len(sells)
                for order in sells:
                    execute(order)
            buys = strategy.orders(
                when, candidates, cash,
                {a: p.shares for a, p in positions.items()},
            )
            n_orders += len(buys)
            for order in buys:
                execute(order)
            rebalance_rows.append(
                {
                    "date": when,
                    "n_orders": n_orders,
                    "n_bought": n_bought,
                    "n_sold": n_sold,
                    "cash_after": cash,
                    **diagnostics,
                }
            )

        v_post = cash + holdings_value
        monthly_rows.append(
            {
                "date": when,
                "deposit": flow,
                "cash": cash,
                "holdings_value": holdings_value,
                "total_value": v_post,
                "costs": costs_today,
                "return": period_return,
                "index": index,
                "n_held": len(positions),
            }
        )
        prev_value = v_pre + flow

    final_value = monthly_rows[-1]["total_value"] if monthly_rows else 0.0
    if monthly_rows:
        cashflows.append((monthly_rows[-1]["date"], final_value))
    return SimulationResult(
        monthly=pd.DataFrame(monthly_rows),
        trades=pd.DataFrame(trade_rows),
        rebalance_log=pd.DataFrame(rebalance_rows),
        initial_cash=float(initial_cash),
        total_costs=total_costs,
        final_value=final_value,
        total_deposits=total_deposits,
        cashflows=cashflows,
    )


def _execute(
    order: Order,
    when: pd.Timestamp,
    cost_rate: float,
    cash: float,
    holdings_value: float,
    positions: dict[object, Position],
    cand_info: pd.DataFrame,
    price_source: SeriesPriceSource,
    delist_after_days: int,
    fractional_shares: bool,
    trade_rows: list[dict],
) -> tuple[float, float]:
    """Execute one order against the books; returns (cash, holdings_value).
    Buys treat `cash_amount` as a budget (whole shares by default, the
    remainder stays in cash); sells liquidate shares at the date's
    quote."""
    if order.side == "buy":
        budget = min(float(order.cash_amount), cash)
        if budget <= 0 or order.asset not in cand_info.index:
            return cash, holdings_value
        row = cand_info.loc[order.asset]
        price = float(row["price"])
        shares = budget / (price * (1.0 + cost_rate))
        if not fractional_shares:
            # tolerance far below a cent, so float noise in the budget
            # split (e.g. 749.9999999999999) can't drop a whole share
            shares = math.floor(shares + 1e-9)
        if shares <= 0:
            return cash, holdings_value
        gross = shares * price
        cost = gross * cost_rate
        spend = gross + cost
        position = positions.setdefault(
            order.asset, Position(ticker=str(row.get("ticker", order.asset)))
        )
        position.shares += shares
        position.cost_basis += spend
        cash -= spend
        holdings_value += gross
        trade_rows.append(
            {
                "date": when,
                "asset": order.asset,
                "ticker": position.ticker,
                "side": "buy",
                "reason": order.reason,
                "shares": shares,
                "price": price,
                "price_date": when,
                "gross": gross,
                "cost": cost,
                "combined_score": float(
                    row.get("combined_score", float("nan"))
                ),
                **(
                    {"group": row["group"]}
                    if "group" in cand_info.columns
                    else {}
                ),
                # per-model scores, for line-by-line sanity checks
                **{
                    c: float(row[c])
                    for c in cand_info.columns
                    if c.startswith("score_")
                },
            }
        )
        return cash, holdings_value

    if order.side == "sell":
        position = positions.get(order.asset)
        held = position.shares if position else 0.0
        shares = min(float(order.shares), held)
        if not fractional_shares:
            shares = math.floor(shares)
        if shares <= 0:
            return cash, holdings_value
        quote = price_source.asof(order.asset, when, delist_after_days)
        if quote is None:
            return cash, holdings_value  # the delisting pass handles it
        price = quote[0]
        gross = shares * price
        cost = gross * cost_rate
        basis = position.cost_basis * (shares / position.shares)
        position.shares -= shares
        position.cost_basis -= basis
        if position.shares <= 0:
            del positions[order.asset]
        cash += gross - cost
        holdings_value -= gross
        trade_rows.append(
            {
                "date": when,
                "asset": order.asset,
                "ticker": position.ticker,
                "side": "sell",
                "reason": order.reason,
                "shares": shares,
                "price": price,
                "price_date": when,
                "gross": gross,
                "cost": cost,
                "cost_basis": basis,
                "profit": (gross - cost) - basis,
            }
        )
        return cash, holdings_value

    raise ValueError(f"unknown order side {order.side!r}")


def deposit_schedule(
    monthly_cash: float, growth_per_year: float, origin: pd.Timestamp
) -> float | Callable[[pd.Timestamp], float]:
    """The deposit for a buy date: `monthly_cash` grown at
    `growth_per_year` since `origin` (compounded continuously by elapsed
    years), or the flat amount when the growth is zero (decision 84)."""
    if not growth_per_year:
        return float(monthly_cash)
    origin = pd.Timestamp(origin)

    def deposit(when: pd.Timestamp) -> float:
        years = (pd.Timestamp(when) - origin) / pd.Timedelta(days=365.25)
        return float(monthly_cash) * (1.0 + float(growth_per_year)) ** years

    return deposit
