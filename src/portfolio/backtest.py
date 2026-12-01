"""`vml-backtest`: run one portfolio strategy config end to end.

Wiring, in order: load the pinned dataset and price panel; load the
walk-forward model bundles and validate them against the config (same
dataset version, walkforward scheme, probabilistic where the combination
needs it); derive the buy window from the intersection of every bundle's
fold years; simulate the strategy and the benchmark through the same
engine from the same starting sum and deposits; write the report + artifacts; log the
run — completed or failed — to the results store under scheme
``backtest``, so strategy configurations count as trials like any other.
"""

from __future__ import annotations

import traceback
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from harness.dataset import Dataset
from harness.errors import ConfigError, DatasetValidationError
from harness.results import ResultsStore, git_sha, new_run_id
from harness.runner import (
    DEFAULT_DATA_ROOT,
    DEFAULT_MODELS,
    DEFAULT_REPORTS,
    DEFAULT_RESULTS,
)
from portfolio.config import BacktestConfig
from portfolio.crosssection import CrossSectionBuilder
from portfolio.engine import deposit_schedule, run_simulation
from portfolio.prices import (
    PricePanel,
    expensed_benchmark_source,
    stock_price_source,
)
from portfolio.report import (
    BUY_OUTCOME_HORIZONS,
    SIZE_COLUMN,
    buy_outcome_table,
    buy_outcomes,
    cagr,
    candidate_outcomes,
    deposit_schedule_table,
    headline_table,
    max_drawdown,
    period_table,
    reference_table,
    render_equity_plot,
    write_backtest_report,
    xirr,
)
from portfolio.signals import (
    ModelSet,
    apply_filters,
    apply_min_score,
    candidate_rank_pct,
    combine_scores,
    review_held,
    score_floors,
    sell_filter_specs,
    sell_score_floors,
    validate_filter_columns,
)
from portfolio.strategy import BuyAndHoldTopK, build_strategy

#: Scheme recorded in the results store for backtest runs — distinct from
#: every split scheme, so backtests can never be mistaken for (or counted
#: among) per-cell walk-forward trials, but still accumulate their own
#: trial count.
BACKTEST_SCHEME = "backtest"

#: Where simulated year-end refits are cached across runs (git-ignored,
#: under the model-bundle directory). A refit is fully determined by
#: (train config hash, dataset version, trade year, label lag), so runs
#: that only change strategy parameters reuse the identical models.
DEFAULT_REFIT_CACHE = DEFAULT_MODELS / "refits"


class CandidateFeed:
    """Scored, filtered, priced candidates for one rebalance date, a
    review of the held book against the sell criteria (when the strategy
    sells), and the funnel diagnostics the report aggregates."""

    def __init__(
        self,
        builder: CrossSectionBuilder,
        model_set: ModelSet,
        config: BacktestConfig,
        stock_source,
        evaluate_sells: bool = False,
    ):
        self.builder = builder
        self.model_set = model_set
        self.config = config
        self.stock_source = stock_source
        self.floors = score_floors(config, model_set.names)
        self.evaluate_sells = evaluate_sells
        self.sell_floors = sell_score_floors(config, model_set.names)
        self.sell_filters = sell_filter_specs(config)
        #: every priced candidate of every rebalance (asset, date,
        #: price, and size when the cross-section has it): the stocks
        #: the buys were chosen from, for the report's reference tables
        self.candidate_log: list[pd.DataFrame] = []

    def __call__(self, when: pd.Timestamp, held_assets: list):
        config = self.config
        xs = self.builder.at(when)
        scored = self.model_set.score(xs, int(when.year))
        cols = self.model_set.score_columns

        after_floor = apply_min_score(scored, self.floors)
        after_filters = apply_filters(after_floor, config.filters)
        after_inv = apply_filters(after_filters, config.investability)

        rows = after_inv.copy()
        rows["combined_score"] = combine_scores(rows, cols, config.combine)

        prices, kept = [], []
        for idx, permaticker in rows["permaticker"].items():
            quote = self.stock_source.asof(
                int(permaticker), when, config.max_quote_age_days
            )
            if quote is not None:
                prices.append(quote[0])
                kept.append(idx)
        priced = rows.loc[kept].copy()
        priced["price"] = prices
        priced = priced.rename(columns={"permaticker": "asset"})
        # the group travels with every candidate, capped or not, so the
        # trade log and the report can say what was bought
        if config.group_column in priced.columns:
            priced["group"] = priced[config.group_column]
        elif config.max_per_group is not None:
            raise ConfigError(
                f"group_column {config.group_column!r} is not a column "
                "of the cross-section (key_meta, features, ranks, "
                "sector_ranks)"
            )
        if config.weighting == "marketcap":
            if "log_marketcap" not in priced.columns:
                raise ConfigError(
                    "weighting = 'marketcap' needs `log_marketcap` in the "
                    "cross-section (a manifest feature column)"
                )
            priced["weight_basis"] = np.exp(
                priced["log_marketcap"].to_numpy(dtype=float)
            )
        logged = priced[["asset", "price"]].copy()
        logged["date"] = when
        if SIZE_COLUMN in priced.columns:
            logged["size"] = priced[SIZE_COLUMN].to_numpy(dtype=float)
        self.candidate_log.append(logged)
        keep = [
            "asset", "ticker", "group", "combined_score", "price",
            "weight_basis",
        ] + cols
        priced = priced[[c for c in keep if c in priced.columns]]
        priced = priced.sort_values(
            ["combined_score", "asset"], ascending=[False, True],
            kind="mergesort",
        ).reset_index(drop=True)

        # the held book is judged on the scored, unfiltered
        # cross-section: dropping out of the top-K or the buy screen is
        # not a sell — failing the sell criteria is. A rank criterion
        # ([sell] max_rank_pct) reads the month's candidate ranking.
        held_review = (
            review_held(
                scored, held_assets, self.sell_floors, self.sell_filters,
                rank_pct=(
                    candidate_rank_pct(priced)
                    if config.sell_max_rank_pct is not None
                    else None
                ),
                max_rank_pct=config.sell_max_rank_pct,
            )
            if self.evaluate_sells
            else pd.DataFrame(columns=["passes_sell", "sell_reason"])
        )

        diagnostics = {
            "n_cross_section": len(xs),
            "n_after_min_score": len(after_floor),
            "n_after_filters": len(after_filters),
            "n_after_investability": len(after_inv),
            "n_priced": len(priced),
        }
        if self.evaluate_sells:
            diagnostics["n_flagged_sell"] = int(
                (~held_review["passes_sell"]).sum()
            )
        return priced, held_review, diagnostics


def _cross_section_columns(
    config: BacktestConfig, model_set: ModelSet
) -> set[str]:
    """Every column a run reads off the cross-section: the bundles'
    inputs, all filters, the group column, and the two size columns."""
    return (
        {c for b in model_set.bundles for c in b.feature_columns}
        | {
            f.column
            for f in (
                *config.filters, *config.investability,
                *(config.sell_filters or ()),
            )
        }
        | {config.group_column, SIZE_COLUMN, "log_marketcap"}
    )


def _derive_window(
    config: BacktestConfig, model_set: ModelSet, panel: PricePanel
) -> tuple[list[int], date, date, date]:
    """(buy_years, start, buy_end, valuation_end).

    Buys start no earlier than the latest first-fold year across the
    bundles (before that, no honestly-trained model exists for some
    bundle) and by default continue through the whole valuation window —
    trade years past a bundle's last fold are served per the
    `model_update` policy (a live portfolio does not stop because the
    fold calendar did). The config window can
    narrow both ends.
    """
    panel_end = panel.trading_days[-1].date()
    valuation_end = config.valuation_end or panel_end
    if valuation_end > panel_end:
        valuation_end = panel_end

    first_year = model_set.first_serveable_year()
    if config.start is not None and config.start.year > first_year:
        first_year = config.start.year
    buy_end = min(config.end or valuation_end, valuation_end)
    if buy_end.year < first_year:
        raise ConfigError(
            f"the window ends {buy_end}, before any trade year every "
            f"bundle can serve (first serveable year: "
            f"{model_set.first_serveable_year()})"
        )
    years = list(range(first_year, buy_end.year + 1))
    start = max(config.start or date(first_year, 1, 1), date(first_year, 1, 1))
    if valuation_end < buy_end:
        raise ConfigError(
            f"valuation_end {valuation_end} precedes the last buy date "
            f"{buy_end}"
        )
    return years, start, buy_end, valuation_end


def run_backtest(
    config: BacktestConfig,
    *,
    data_root: str | Path = DEFAULT_DATA_ROOT,
    results_path: str | Path = DEFAULT_RESULTS,
    reports_dir: str | Path = DEFAULT_REPORTS,
    refit_cache_dir: str | Path | None = DEFAULT_REFIT_CACHE,
    config_path: str = "",
) -> dict:
    """Run one backtest config. Returns a summary dict; raises after
    logging on failure."""
    store = ResultsStore(results_path)
    run_id = new_run_id()
    sha = git_sha()
    base_row = {
        "run_id": run_id,
        "experiment": config.name,
        "config_hash": config.config_hash,
        "config_path": config_path,
        "dataset_version": config.dataset_version,
        "git_sha": sha,
        "scheme": BACKTEST_SCHEME,
        "label": config.combine,
        "model": config.strategy,
    }

    try:
        dataset = Dataset(Path(data_root) / config.dataset_version)
        base_row["dataset_sha256"] = dataset.data_sha256
        panel = PricePanel(Path(data_root) / config.prices_version)
        model_set = ModelSet(list(config.bundles))
        model_set.validate_against(config, dataset)
        validate_filter_columns(config.filters, dataset, "[[filters]]")
        validate_filter_columns(
            config.investability, dataset, "[[investability]]"
        )
        if config.sell_filters is not None:
            validate_filter_columns(
                config.sell_filters, dataset, "[[sell.filters]]"
            )

        buy_years, start, buy_end, valuation_end = _derive_window(
            config, model_set, panel
        )
        # resolve a model per (bundle, trade year) up front: fold models
        # where folds exist, the model_update policy past them (refits
        # cached on disk across runs)
        model_set.prepare(
            buy_years,
            dataset,
            config.model_update,
            config.label_lag_days,
            refit_cache_dir=refit_cache_dir,
        )
        dataset.release_frames()
        buy_dates = panel.month_first_trading_days(start, buy_end)
        if not buy_dates:
            raise DatasetValidationError(
                f"price panel {panel.version} has no trading days in the "
                f"buy window [{start}, {buy_end}]"
            )
        all_dates = panel.month_first_trading_days(start, valuation_end)
        final_days = panel.trading_days[
            panel.trading_days <= pd.Timestamp(valuation_end)
        ]
        dates = sorted(set(all_dates) | {final_days[-1]})

        # coverage sanity: a survivor-only or truncated panel would
        # quietly bias everything downstream of it
        dataset_pts = set(
            int(p) for p in dataset.frame(["permaticker"])["permaticker"].unique()
        )
        covered = len(dataset_pts & panel.permatickers)
        coverage = covered / len(dataset_pts) if dataset_pts else 0.0
        if coverage < 0.5:
            raise DatasetValidationError(
                f"price panel {panel.version} covers only {covered}/"
                f"{len(dataset_pts)} dataset permatickers — refusing to "
                "backtest against a panel that lost half the universe "
                "(survivorship suspicion)"
            )

        strategy = build_strategy(
            config.strategy, config.top_k, config.weighting,
            config.max_per_group, config.sell_top_k,
        )
        sells = getattr(strategy, "uses_sell_criteria", False)
        if config.has_sell_criteria and not sells:
            raise ConfigError(
                f"a [sell] section is configured but strategy "
                f"{config.strategy!r} does not read one — use "
                "'sell_below_criteria' (or drop the section)"
            )
        stock_source = stock_price_source(panel)
        feed = CandidateFeed(
            CrossSectionBuilder(
                dataset, config.max_staleness_days,
                _cross_section_columns(config, model_set),
            ),
            model_set,
            config,
            stock_source,
            evaluate_sells=sells,
        )
        deposit = deposit_schedule(
            config.monthly_cash, config.deposit_growth_per_year,
            pd.Timestamp(buy_dates[0]),
        )
        contributes = config.monthly_cash > 0
        strategy_result = run_simulation(
            dates=dates,
            rebalance_dates=set(buy_dates),
            initial_cash=config.initial_cash,
            price_source=stock_source,
            strategy=strategy,
            candidates_fn=feed,
            cost_bps=config.cost_bps,
            delist_after_days=config.delist_after_days,
            fractional_shares=config.fractional_shares,
            deposit=deposit,
        )

        bench_source = expensed_benchmark_source(
            panel, config.benchmark_expense_bps_per_year
        )
        bench_asset = panel.benchmark_name

        def bench_candidates(when: pd.Timestamp, held_assets: list):
            quote = bench_source.asof(bench_asset, when, 0)
            if quote is None:
                raise DatasetValidationError(
                    f"benchmark has no print on trading day {when.date()}"
                )
            frame = pd.DataFrame(
                {"asset": [bench_asset], "ticker": [bench_asset],
                 "combined_score": [1.0], "price": [quote[0]]}
            )
            review = pd.DataFrame(columns=["passes_sell", "sell_reason"])
            return frame, review, {}

        benchmark_result = run_simulation(
            dates=dates,
            # without deposits: bought once, in full, and held, what the
            # starting sum would have become in the index. With deposits
            # each one buys, in the run's own kind of shares
            rebalance_dates=set(buy_dates) if contributes else {buy_dates[0]},
            initial_cash=config.initial_cash,
            price_source=bench_source,
            strategy=BuyAndHoldTopK(top_k=1, weighting="equal"),
            candidates_fn=bench_candidates,
            cost_bps=config.benchmark_cost_bps,
            delist_after_days=config.delist_after_days,
            fractional_shares=config.fractional_shares or not contributes,
            deposit=deposit,
        )

        # every artifact is stamped with the config hash: reruns of an
        # edited config land next to (not on top of) earlier ones
        out_dir = Path(reports_dir) / "backtest"
        stem = f"{config.name}_{config.config_hash}"
        artifacts = _write_artifacts(
            out_dir, stem, strategy_result, benchmark_result
        )
        artifacts["equity_plot"] = render_equity_plot(
            strategy_result,
            benchmark_result,
            out_dir / f"{stem}_equity.png",
            f"{config.name} — strategy vs {panel.benchmark_name}, "
            + (
                "identical monthly deposits" if contributes
                else "the same starting sum"
            ),
        )
        buy_frame = buy_outcomes(
            strategy_result.trades, panel, valuation_end,
            every_buy=strategy_result.has_contributions,
        )
        candidate_frame = candidate_outcomes(
            pd.concat(feed.candidate_log, ignore_index=True)
            if feed.candidate_log
            else pd.DataFrame(),
            panel,
            valuation_end,
        )
        configurations_tried = _backtest_configurations_tried(
            store, config.dataset_version, config.config_hash
        )
        # the deposits spread differently (decision 84); no starting sum
        schedule_table = (
            deposit_schedule_table(strategy_result, benchmark_result)
            if contributes and not config.initial_cash
            else None
        )
        report_path = write_backtest_report(
            path=out_dir / f"{stem}.md",
            config=config,
            run_id=run_id,
            git_sha=sha,
            dataset=dataset,
            panel=panel,
            model_set=model_set,
            strategy_result=strategy_result,
            benchmark_result=benchmark_result,
            buy_years=buy_years,
            buy_end=pd.Timestamp(buy_end),
            valuation_end=pd.Timestamp(valuation_end),
            configurations_tried=configurations_tried,
            artifacts=artifacts,
            buy_outcome_frame=buy_frame,
            candidate_outcome_frame=candidate_frame,
            schedule_table=schedule_table,
        )

        headline = headline_table(strategy_result, benchmark_result)
        metrics = {
            "final_value": strategy_result.final_value,
            **_return_metrics(strategy_result, benchmark_result),
            "max_drawdown": max_drawdown(strategy_result.monthly["index"]),
            "costs_paid": strategy_result.total_costs,
            "benchmark_final_value": benchmark_result.final_value,
            "benchmark_max_drawdown": max_drawdown(
                benchmark_result.monthly["index"]
            ),
            "prices_version": panel.version,
            "buy_years": f"{buy_years[0]}-{buy_years[-1]}",
            # the years that judge (through 2020) and the years beside
            # them (decision 85.1): `cagr_to_2020`, `cagr_from_2021`, ...
            **{
                f"{col}_{row['key']}": row[col]
                for _, row in period_table(
                    strategy_result, benchmark_result
                ).iterrows()
                if row["key"] != "whole" and not contributes
                for col in ("cagr", "benchmark_cagr", "drawdown",
                            "benchmark_drawdown")
            },
            # decision 84: the final value under other deposit schedules,
            # from the time-weighted path (no re-run)
            **{
                f"{prefix}final_value_{row['key']}": row[leg]
                for prefix, leg in (
                    ("", "strategy"), ("benchmark_", "benchmark")
                )
                if schedule_table is not None
                for _, row in schedule_table.iterrows()
            },
            **_buy_outcome_metrics(buy_frame),
            **_reference_metrics(buy_frame, candidate_frame),
        }
        store.append(
            {
                **base_row,
                "status": "completed",
                "fold": f"{buy_years[0]}-{buy_years[-1]}",
                "n_test_rows": len(strategy_result.monthly),
                "metrics_json": {
                    k: v for k, v in metrics.items() if v is not None
                },
            }
        )
        return {
            "run_id": run_id,
            "status": "completed",
            "buy_years": buy_years,
            "headline": headline,
            "report_path": report_path,
            "artifacts": artifacts,
            "strategy_result": strategy_result,
            "benchmark_result": benchmark_result,
        }
    except Exception as exc:
        store.append(
            {
                **base_row,
                "status": "failed",
                "error": f"{type(exc).__name__}: {exc}",
            }
        )
        raise


def _return_metrics(strategy, benchmark) -> dict:
    """The return columns of a ledger row. A run without deposits has one
    return, `cagr`. A run with deposits has two, under the names such
    rows have always had (`mwr_annualized`, `twr_cagr`), so the two kinds
    of run never share a column (decision 91)."""
    if strategy.has_contributions:
        return {
            "deposits": strategy.total_deposits,
            **(
                {"initial_cash": strategy.initial_cash}
                if strategy.initial_cash else {}
            ),
            "mwr_annualized": xirr(strategy.cashflows),
            "twr_cagr": cagr(strategy.monthly),
            "benchmark_mwr_annualized": xirr(benchmark.cashflows),
            "benchmark_twr_cagr": cagr(benchmark.monthly),
        }
    return {
        "initial_cash": strategy.initial_cash,
        "cagr": cagr(strategy.monthly),
        "benchmark_cagr": cagr(benchmark.monthly),
    }


def _buy_outcome_metrics(buy_frame: pd.DataFrame) -> dict:
    """The pooled row of the buy-outcome table as ledger metrics
    (`buy_mean_excess_3y`, `buy_beat_3y`, ...); empty without buys."""
    table = buy_outcome_table(buy_frame)
    if table.empty:
        return {}
    pooled = table.iloc[-1]
    return {
        f"buy_{key}": float(value)
        for key, value in pooled.items()
        if key not in ("year", "buys") and pd.notna(value)
    }


def _reference_metrics(
    buy_frame: pd.DataFrame, candidate_frame: pd.DataFrame
) -> dict:
    """The pooled row of each reference table as ledger metrics
    (`ref_vs_peers_3y`, `ref_candidates_excess_3y`, ...); empty without
    a candidate log."""
    out: dict = {}
    if candidate_frame is None or candidate_frame.empty:
        return out
    for h in BUY_OUTCOME_HORIZONS:
        table = reference_table(buy_frame, candidate_frame, h)
        if table.empty:
            continue
        for key, value in table.iloc[-1].items():
            if key not in ("year", "buys") and pd.notna(value):
                out[f"ref_{key}_{h}y"] = float(value)
    return out


def _write_artifacts(
    reports_dir: Path, name: str, strategy_result, benchmark_result
) -> dict:
    """CSV artifacts next to the report; `name` already carries the
    config hash."""
    reports_dir.mkdir(parents=True, exist_ok=True)
    equity = strategy_result.monthly.merge(
        benchmark_result.monthly[["date", "total_value", "index"]],
        on="date",
        suffixes=("", "_benchmark"),
    )
    equity_path = reports_dir / f"{name}_equity.csv"
    equity.to_csv(equity_path, index=False)
    trades_path = reports_dir / f"{name}_trades.csv"
    strategy_result.trades.to_csv(trades_path, index=False)
    rebalance_path = reports_dir / f"{name}_rebalances.csv"
    strategy_result.rebalance_log.to_csv(rebalance_path, index=False)
    return {
        "equity_curve": equity_path,
        "trades": trades_path,
        "rebalances": rebalance_path,
    }


def _backtest_configurations_tried(
    store: ResultsStore, dataset_version: str, current_hash: str
) -> int:
    """Distinct backtest configs ever run against this dataset version,
    counting the current one (it is appended to the store after the
    report is written)."""
    df = store.load()
    if df.empty:
        return 1
    sel = df[
        (df["scheme"] == BACKTEST_SCHEME)
        & (df["dataset_version"] == dataset_version)
    ]
    hashes = set(sel["config_hash"]) | {current_hash}
    return len(hashes)


def run_backtest_file(path: str | Path, **kwargs) -> dict:
    config = BacktestConfig.from_file(path)
    return run_backtest(config, config_path=str(path), **kwargs)


def _main(argv=None) -> int:
    import argparse

    parser = argparse.ArgumentParser(
        description="Backtest a portfolio strategy config "
        "(experiments/portfolios/*.toml) against walk-forward fold "
        "models and a versioned price panel; the benchmark leg starts from "
        "the same sum under the same accounting."
    )
    parser.add_argument(
        "config", help="path to an experiments/portfolios/*.toml config"
    )
    parser.add_argument("--data-root", default=str(DEFAULT_DATA_ROOT))
    parser.add_argument("--results", default=str(DEFAULT_RESULTS))
    parser.add_argument("--reports-dir", default=str(DEFAULT_REPORTS))
    parser.add_argument(
        "--refit-cache",
        default=str(DEFAULT_REFIT_CACHE),
        help="directory where simulated year-end refits are cached "
        "across runs, keyed by (train config hash, dataset version, "
        f"trade year, label lag) (default {DEFAULT_REFIT_CACHE})",
    )
    parser.add_argument(
        "--no-refit-cache",
        action="store_true",
        help="refit from scratch and don't write the cache",
    )
    args = parser.parse_args(argv)
    try:
        summary = run_backtest_file(
            args.config,
            data_root=args.data_root,
            results_path=args.results,
            reports_dir=args.reports_dir,
            refit_cache_dir=None if args.no_refit_cache else args.refit_cache,
        )
    except Exception:
        traceback.print_exc()
        print("backtest FAILED (logged to the results store)")
        return 1
    years = summary["buy_years"]
    print(
        f"backtest {summary['run_id']} completed: buys {years[0]}–{years[-1]}"
    )
    print(summary["headline"].to_string(index=False))
    print(f"report: {summary['report_path']}")
    return 0


def main() -> None:
    import sys

    sys.exit(_main())
