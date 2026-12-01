# Backtesting: simulate the strategy without the deployed models

A deployment bundle is refit on all labeled history, so backtesting it
would score the past with a model that has seen it. `vml-backtest`
instead consumes the **walk-forward fold bundles** `vml-run` saves: a
trade in year Y is scored by the fold-Y models — trained, purged, and
embargoed on years before Y — which is exactly "update the models at the
end of each calendar year". One TOML in `experiments/portfolios/`
declares the whole strategy. An example, the candidate's structure:

```toml
name = "bt_<what it is>"
dataset_version = "dataset_v1.5.1"
prices_version = "prices_v1.0"
bundles = ["experiments/models/<a walk-forward bundle>", "..."]
[signal]
combine = "mean_rank"
[[investability]]
column = "dollar_volume_3m_rank"
op = ">="
value = 0.2
[portfolio]
strategy = "hold_top_k"
top_k = 10
weighting = "equal"
initial_cash = 10000.0
max_per_group = 2
[execution]
cost_bps = 35.0
max_quote_age_days = 3
[window]
start = 2005-01-01
```

The parts:

- the model bundles and how their scores combine (`product` = AllProb,
  `mean`, `min`, `mean_rank`, `worst_rank`) plus an optional per-model
  `min_score`; `worst_rank` ranks a stock by its rank in the model that
  likes it least (ties by the mean rank): the stocks in every model's
  top N, for every N at once;
- declared column filters (e.g. `revenue_trend_20q > 0`) — validated
  against the manifest's feature/rank groups, so a screen can never
  reference a label;
- a **mandatory investability statement**: `[[investability]]` filters or
  the explicit `investability = "none"` (reported with a warning). A
  bundle trained inside a `[[universe]]` (docs/experiments.md) is
  refused unless the same filters are among the backtest's
  `[[investability]]` or `[[filters]]`: a model only scores stocks of
  the universe it learned from, and its year-end refits stay inside it;
- per-model floors via `[signal.min_scores]` (bundle name → floor,
  overriding the scalar `min_score`);
- the strategy and **mandatory `cost_bps`**. Both strategies trade on
  the first trading day of each month, pick the top K by combined score,
  and weight the picks by score, equally or by market capitalization
  (`weighting = "marketcap"`, from the snapshot's `log_marketcap`).
  Shares are whole; the remainder stays in cash. `hold_top_k` (the
  default, decision 87) sells a holding when it leaves the month's top K
  and not before, buys the new picks towards their target weights with
  the cash, and tops up holdings below their target with what is left.
  A holding that stays is never sold or trimmed, so winners drift above
  their weight. With fewer than K picks the weights spread over the
  picks there are; with none, the portfolio is cash. `[portfolio]
  sell_top_k = 30` is a selling line wider than the buying line: a
  holding is kept while it is among the month's first 30 candidates. It
  keeps one of the K places, only the places left are filled, and the
  group cap counts the whole book.
  `sell_below_criteria` sells any holding that fails the *sell criteria*
  and spreads the proceeds over that month's picks: falling out of the
  top K alone is never a sell there, and a holding whose snapshot aged
  out of the cross-section fails.
  The sell criteria default to the buy criteria; an optional `[sell]`
  section (own `min_score`/`min_scores`/`filters`) states a hysteresis
  band explicitly (buy > 0.7, sell < 0.5). `[sell] max_rank_pct = 0.3`
  adds a criterion relative to the month's cross-section: a holding is
  sold once it is no longer among the top 30% of the month's buy
  candidates by combined score (after every buy screen), or is not a
  candidate at all. A score floor means different things in different
  years (fold models score hotter before a crash than after one) and a
  `mean_rank` combination has no score to floor; the rank criterion
  works for both, with the band between the top K that is bought and
  the top share that is kept as the hysteresis. New portfolio-management
  ideas plug in as new `Strategy` classes without touching the engine;
- an optional **group cap**, `[portfolio] max_per_group = 2`: at each
  rebalance the candidates are walked in score order and a stock is
  skipped once that many of the month's buys already share its group
  (`group_column`, default `sector`; a NULL group counts as one group).
  It caps a month's buys, not the book: what is already held is not
  counted. A selection rule like the investability filter, stated in
  the report and part of the config hash when set. Every report, capped
  or not, carries "What was bought": the share of buys per group and
  the largest group of each year, because a portfolio whose buys sit
  in one sector is one bet however many stocks it holds;
- the `model_update` policy for trade years past a bundle's last fold
  (the fold calendar stops where test labels stop being observable, but
  a live portfolio keeps trading): `"refit"` (default) simulates the
  real year-end procedure — the bundle's config refit on every row
  whose label window was observable by Jan 1 of the trade year
  (manual.md §4 rule 7 applied point-in-time; no split tags read, no
  test set) — while `"frozen"` keeps the last fold's model. Refits are
  cached on disk (`experiments/models/refits/`, git-ignored) keyed by
  (train config hash, dataset version, trade year, label lag), so
  re-running with different strategy parameters reuses the identical
  models — the report's refit appendix marks each row `fit` or `cache`
  (`--refit-cache DIR` moves the cache, `--no-refit-cache` bypasses
  it). Reports flag that these years overlap the sealed holdout era:
  context, never a selection signal;
- the simulation window (defaults: buys start at the latest first-fold
  year across the bundles and continue to the price
  panel's end; `[window] start` trims the early thin years);
- the starting sum, `[portfolio] initial_cash` (default 10,000), the
  same in both legs. The benchmark is bought once, whole, in fractional
  shares, and never traded again. Nothing is added later (decision 87), so a run has
  one return and the CAGR ranks the legs as the final value does. The
  last valuation date does not trade;
- optional contributions, `[portfolio] monthly_cash` (default 0, the
  template of record): a deposit on every rebalance date, in both legs,
  alone or on top of `initial_cash` (a config that states `monthly_cash`
  and no `initial_cash` starts with no sum, as configs written before
  decision 87 did). `[window] deposit_growth_per_year` grows it. With
  deposits the engine keeps the accounting of the old template: each
  deposit buys the benchmark, the last date trades, every buy counts in
  the buy tables, `cagr` in the report is money-weighted (XIRR) with the
  time-weighted return beside it, the ledger columns are
  `mwr_annualized` and `twr_cagr`, and a run without a starting sum
  reports its final value under other deposit schedules. `strategy =
  "buy_and_hold"` (buy the month's picks, never sell) is meant for such
  a run; from a starting sum alone it buys the first month's picks and
  afterwards only reinvests delisting proceeds. A run with deposits is
  never compared with one without (decisions 87 and 91);
- an optional expense ratio on the benchmark, `[execution]
  benchmark_expense_bps_per_year` (default 0): the benchmark's price
  series is scaled down by that yearly rate, so the comparison is with
  an index fund rather than the bare index. Taxes are not modeled on
  either leg; the report's assumptions say so.

Monthly point-in-time cross-sections come from `dataset.parquet` itself
(latest completed-quarter median-kind snapshot per stock, staleness-
capped) — **not** from historical inference directories, which are
survivor-only by construction. The benchmark leg (SPY) runs through the
same engine, from the same starting sum, under the same accounting.

Every report carries **"What the buys went on to do"**: each buy read
on its own over the 1 and 3 years after its trade date, from the price
panel, against the benchmark over the same dates, by buy year and
pooled (mean and median excess return a year, share beating the
benchmark, share losing money, share that stopped printing early). A
stock that stops printing exits at its final print and the proceeds
ride the benchmark to the horizon. The pooled row is logged
(`buy_mean_excess_3y`, `buy_beat_3y`, ...). Read it beside the
headline. Only buys that opened a position count (a top-up is not a new
selection), each once, and each is read to the horizon whether or not
the portfolio held it that long. It excludes costs, sizing and the
selling rule, so it is a reading of the selection, not of the portfolio.

Under it, **"Against the stocks they were chosen from"** gives the
same reading for every candidate of every rebalance (each stock that
passed the screens and had a quote), by buy year and pooled, and sets
the buys beside two references:

- *all candidates*, equal-weighted (`candidates_excess`,
  `vs_candidates`);
- *same-size peers*: for each buy, the candidates of its own rebalance
  in its own 5% band of `log_marketcap_rank` (`peers_excess`,
  `vs_peers`; absent when the dataset has no such column).

Read `vs_peers` for the selection. Against a capitalization-weighted
benchmark the average small stock trails by a wide margin in every
period (on `dataset_v1.4`, the smaller half of the investable stocks
by 12 to 33 points a year over three years, 2005 to 2026), so a
ranking that merely prefers large companies beats "all candidates"
without choosing well among them. And when `candidates_excess` and
`peers_excess` are themselves far below zero, the benchmark outran
equal-weighted stocks of every kind: that is a statement about the
benchmark and the period, which no equal-weighted selection from the
universe could have escaped. The pooled rows are logged as
`ref_vs_peers_3y`, `ref_vs_candidates_3y`, `ref_peers_excess_3y`, ...

Reports land in
`reports/backtest/<name>_<config-hash>.*` (report, equity/trades/
rebalances CSVs — trades carry tickers, per-model scores, and realized
profit on sells — and the equity plot), lead with the final value and
the CAGR (the annual growth of the starting sum into the final value;
the metric of record, `cagr` in the report and the ledger) and the worst
drawdown, then the period table (through 2020, the years that judge, and
from 2021, the context; `cagr_to_2020`, `drawdown_to_2020`, ... in the
ledger), the per-year era slice with crash years tagged
(a year runs from the first trading day of January to the first of the
next January: the portfolio is valued monthly, and a month's return is
counted in the year the month starts in; reports written before
2026-10-01 counted it in the year it ended in, so their "2022" is
December 2021 to December 2022),
and the defensive-hypothesis check; runs are logged to
`experiments/results.csv` under scheme `backtest`.

```sh
# 1. train walk-forward bundles for the models the strategy uses
uv run vml-run experiments/<model-config>.toml
# 2. point a portfolio config's `bundles` at those directories, then
uv run vml-backtest experiments/portfolios/<your config>.toml
```

Backtests additionally require a versioned **price panel**
`data/datasets/prices_vX.Y/` (`prices.parquet` — daily total-return
adjusted closes per permaticker, survivorship-free through each stock's
final print; `benchmark.parquet` — SPY, whose dates define the trading
calendar; `manifest.json`). Build it from the upstream repo's raw
Sharadar tables — the same `SEP.closeadj` / `SFP` source the labels are
computed from — with the raw directory symlinked like the datasets:

```sh
ln -s ~/radarash-dataset/data/raw data/raw
uv run python scripts/build_price_panel.py data/raw dataset_v1.1 --out-version prices_v1.0
```

This is the one sanctioned read of raw Sharadar tables in this repo:
the panel carries `(permaticker, date, closeadj)` outcome paths only —
never features — and the consumer contract in `src/portfolio/prices.py`
validates it on load.
