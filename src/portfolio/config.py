"""Backtest strategy config: one TOML file per strategy in
`experiments/portfolios/`.

A config pins everything a portfolio simulation depends on: the model
bundles (walk-forward fold models), the score combination, every filter
(including the investability filter, which must be stated explicitly —
`investability = "none"` is a deliberate, reported choice, never a
default), the portfolio strategy and its sizing, transaction costs
(required — a cost-free backtest is not a result), and the simulation
window. The canonical-JSON SHA-256 is the identity logged with every
run, so backtest configurations count as trials like any other.
"""

from __future__ import annotations

import hashlib
import json
import tomllib
from dataclasses import dataclass, field, replace
from datetime import date
from pathlib import Path

from harness.errors import ConfigError
# the filter spec lives with the harness: experiments screen rows with
# it too (`[[universe]]`); re-exported here for backtest configs
from harness.filters import FILTER_OPS, FilterSpec  # noqa: F401

COMBINE_MODES = ("product", "mean", "min", "mean_rank", "worst_rank")
#: combinations that rank, not score: nothing to size on or floor
RANK_COMBINE_MODES = ("mean_rank", "worst_rank")
#: how a rebalance's cash is split over the picks: by combined score,
#: equally, or by market capitalization (`exp(log_marketcap)` of the
#: snapshot, the cross-section's size column) — the last sizes picks
#: the way a capitalization-weighted index does
WEIGHTINGS = ("score", "equal", "marketcap")
MODEL_UPDATE_POLICIES = ("refit", "frozen")


@dataclass(frozen=True)
class BacktestConfig:
    name: str
    dataset_version: str
    #: `data/datasets/{prices_version}/` price panel (portfolio.prices)
    prices_version: str
    #: walk-forward ModelBundle directories (never deployment bundles)
    bundles: tuple[str, ...]

    # --- signal -----------------------------------------------------------
    #: how per-model scores collapse into the ranking/sizing score
    combine: str = "product"
    #: every model's score must exceed this (None = no per-model floor);
    #: requires probabilistic bundles — raw margins have no common scale
    min_score: float | None = None
    #: per-model overrides of `min_score`, keyed by bundle config name
    #: ([signal.min_scores] table); validated against the loaded bundles
    min_scores: dict = field(default_factory=dict)
    #: how trade years past a bundle's last walk-forward fold are served:
    #: "refit" — simulated year-end deployment refit on rows whose label
    #: window was observable by Jan 1 (data/manual.md §4 rule 7,
    #: point-in-time); "frozen" — keep the last fold's model
    model_update: str = "refit"
    #: days after `snapshot_date + horizon` before a label counts as
    #: observable for refits (terminal-month averaging + settlement)
    label_lag_days: int = 45

    # --- sell criteria (optional [sell] section) --------------------------
    #: whether a [sell] section was given; selling strategies without one
    #: inherit the buy criteria (floors + filters) as the sell criteria
    has_sell_criteria: bool = False
    #: if [sell] names any floor key, sell floors come solely from these
    #: two (no silent mixing with the buy floors)
    sell_min_score: float | None = None
    sell_min_scores: dict = field(default_factory=dict)
    #: None = inherit the buy [[filters]]; [] (an explicit empty
    #: `filters = []`) = no column screens on sells
    sell_filters: tuple[FilterSpec, ...] | None = None
    #: a held position passes only while it is among this top share of
    #: the month's buy candidates by combined score (None = no rank
    #: criterion). Relative to the month's cross-section, so it means
    #: the same in a year of high scores and a year of low ones, and it
    #: works for a mean_rank combination, which has no score to floor.
    sell_max_rank_pct: float | None = None
    #: a snapshot older than this at the trade date drops out of the
    #: cross-section (stale fundamentals are not a tradable signal)
    max_staleness_days: int = 200
    #: feature/rank column screens (e.g. revenue_trend_20q > 0)
    filters: tuple[FilterSpec, ...] = ()
    #: the liquidity screen (CLAUDE.md: backtests without one are flagged);
    #: () with investability_none=True is the explicit, reported opt-out
    investability: tuple[FilterSpec, ...] = ()
    investability_none: bool = False

    # --- portfolio --------------------------------------------------------
    strategy: str = "hold_top_k"
    top_k: int = 25
    weighting: str = "score"
    #: the sum both legs start with
    initial_cash: float = 10_000.0
    #: added to both legs on every rebalance date; 0 = one starting sum
    #: and no contributions, the template of record (decisions 87, 91)
    monthly_cash: float = 0.0
    #: `hold_top_k` only: a holding is kept while among the first this
    #: many candidates (None = the buying line, `top_k`); decision 89
    sell_top_k: int | None = None
    #: at most this many of one rebalance's buys may share a value of
    #: `group_column` (None = no cap). A selection rule, like the
    #: investability filter: candidates are walked in score order and a
    #: stock is skipped once its group is full
    max_per_group: int | None = None
    #: the cross-section column the cap groups on; a NULL is its own
    #: group ("unknown"), capped like any other
    group_column: str = "sector"

    # --- execution --------------------------------------------------------
    #: round-trip friction per side, in basis points — required in the
    #: TOML (no default): a backtest without transaction costs is not a
    #: reportable result
    cost_bps: float = 0.0
    benchmark_cost_bps: float = 0.0
    #: a candidate must have printed within this many calendar days of the
    #: trade date to be buyable (0 = must print on the trade date)
    max_quote_age_days: int = 0
    #: a held position whose last print is older than this is treated as
    #: delisted and liquidated at its final print
    delist_after_days: int = 30
    #: whole shares by default (buy budgets round down; the remainder
    #: stays in cash); True restores exact fractional spending
    fractional_shares: bool = False
    #: a yearly drag on the benchmark's price series, in basis points
    #: (an index fund's expense ratio); 0 compares with the bare index
    benchmark_expense_bps_per_year: float = 0.0

    # --- window (optional; defaults derived from folds and the panel) ----
    start: date | None = None
    end: date | None = None
    valuation_end: date | None = None
    #: the monthly deposit grows at this yearly rate from the first buy
    #: date (0 = the flat schedule); decision 84
    deposit_growth_per_year: float = 0.0

    @classmethod
    def from_file(cls, path: str | Path) -> "BacktestConfig":
        path = Path(path)
        try:
            with open(path, "rb") as fh:
                raw = tomllib.load(fh)
        except (OSError, tomllib.TOMLDecodeError) as exc:
            raise ConfigError(f"cannot read backtest config {path}: {exc}") from exc
        return cls.from_dict(raw, source=str(path))

    @classmethod
    def from_dict(cls, raw: dict, source: str = "<dict>") -> "BacktestConfig":
        for key in ("dataset_version", "prices_version", "bundles"):
            if key not in raw:
                raise ConfigError(
                    f"backtest config {source} lacks required field {key!r}"
                )
        bundles = tuple(str(b) for b in raw["bundles"])
        if not bundles:
            raise ConfigError(f"backtest config {source}: bundles is empty")

        signal = raw.get("signal", {})
        combine = signal.get("combine", "product")
        if combine not in COMBINE_MODES:
            raise ConfigError(
                f"backtest config {source}: combine {combine!r} not in "
                f"{list(COMBINE_MODES)}"
            )
        min_score = signal.get("min_score")
        if min_score is not None:
            min_score = float(min_score)
        min_scores_raw = signal.get("min_scores", {})
        if not isinstance(min_scores_raw, dict):
            raise ConfigError(
                f"backtest config {source}: [signal.min_scores] must be a "
                "table of bundle-name = floor entries"
            )
        min_scores = {str(k): float(v) for k, v in min_scores_raw.items()}
        model_update = signal.get("model_update", "refit")
        if model_update not in MODEL_UPDATE_POLICIES:
            raise ConfigError(
                f"backtest config {source}: model_update {model_update!r} "
                f"not in {list(MODEL_UPDATE_POLICIES)}"
            )

        filters = tuple(
            FilterSpec.from_table(t, source, "[[filters]]")
            for t in raw.get("filters", ())
        )

        inv_raw = raw.get("investability")
        if inv_raw is None:
            raise ConfigError(
                f"backtest config {source} must state an investability "
                "filter: [[investability]] entries, or the explicit "
                'opt-out investability = "none" (there is no upstream '
                "liquidity floor; an unstated filter is not a default)"
            )
        if inv_raw == "none":
            investability, investability_none = (), True
        elif isinstance(inv_raw, list):
            investability = tuple(
                FilterSpec.from_table(t, source, "[[investability]]")
                for t in inv_raw
            )
            if not investability:
                raise ConfigError(
                    f"backtest config {source}: [[investability]] is empty; "
                    'use investability = "none" to opt out explicitly'
                )
            investability_none = False
        else:
            raise ConfigError(
                f"backtest config {source}: investability must be "
                '[[investability]] tables or the string "none"'
            )

        sell_raw = raw.get("sell")
        has_sell_criteria = sell_raw is not None
        sell_min_score, sell_min_scores, sell_filters = None, {}, None
        sell_max_rank_pct = None
        if has_sell_criteria:
            if not isinstance(sell_raw, dict):
                raise ConfigError(
                    f"backtest config {source}: [sell] must be a table "
                    "(min_score, min_scores, filters)"
                )
            unknown = sorted(set(sell_raw) - {"min_score", "min_scores",
                                              "filters", "max_rank_pct"})
            if unknown:
                raise ConfigError(
                    f"backtest config {source}: unknown [sell] keys "
                    f"{unknown}; expected min_score, min_scores, filters, "
                    "max_rank_pct"
                )
            if "max_rank_pct" in sell_raw:
                pct = sell_raw["max_rank_pct"]
                if (
                    isinstance(pct, bool)
                    or not isinstance(pct, (int, float))
                    or not 0.0 < float(pct) <= 1.0
                ):
                    raise ConfigError(
                        f"backtest config {source}: [sell] max_rank_pct "
                        f"must be a share in (0, 1], got {pct!r}"
                    )
                sell_max_rank_pct = float(pct)
            if "min_score" in sell_raw:
                sell_min_score = float(sell_raw["min_score"])
            raw_scores = sell_raw.get("min_scores", {})
            if not isinstance(raw_scores, dict):
                raise ConfigError(
                    f"backtest config {source}: [sell.min_scores] must be "
                    "a table of bundle-name = floor entries"
                )
            sell_min_scores = {
                str(k): float(v) for k, v in raw_scores.items()
            }
            if "filters" in sell_raw:
                sell_filters = tuple(
                    FilterSpec.from_table(t, source, "[[sell.filters]]")
                    for t in sell_raw["filters"]
                )

        pf = raw.get("portfolio", {})
        weighting = pf.get("weighting", "score")
        if weighting not in WEIGHTINGS:
            raise ConfigError(
                f"backtest config {source}: weighting {weighting!r} not in "
                f"{list(WEIGHTINGS)}"
            )
        if weighting == "score" and combine in RANK_COMBINE_MODES:
            raise ConfigError(
                f"backtest config {source}: weighting = 'score' cannot size "
                f"on a {combine} combination (ranks are not weights); use "
                "weighting = 'equal'"
            )
        top_k = int(pf.get("top_k", 25))
        if top_k < 1:
            raise ConfigError(f"backtest config {source}: top_k must be >= 1")
        strategy = str(pf.get("strategy", "hold_top_k"))
        # decision 91: contributions are an option of a config, off by
        # default. A config that states a monthly deposit and no starting
        # sum is one written before decision 87, which started with none.
        monthly_cash = float(pf.get("monthly_cash", 0.0))
        if monthly_cash < 0:
            raise ConfigError(
                f"backtest config {source}: monthly_cash must be >= 0"
            )
        initial_cash = float(
            pf.get("initial_cash", 0.0 if monthly_cash else 10_000.0)
        )
        if initial_cash < 0 or not (initial_cash or monthly_cash):
            raise ConfigError(
                f"backtest config {source}: initial_cash must be > 0 (or "
                "0 beside a positive monthly_cash)"
            )
        sell_top_k = pf.get("sell_top_k")
        if sell_top_k is not None:
            if isinstance(sell_top_k, bool) or not isinstance(sell_top_k, int):
                raise ConfigError(
                    f"backtest config {source}: sell_top_k must be an "
                    f"integer, got {sell_top_k!r}"
                )
            if strategy != "hold_top_k":
                raise ConfigError(
                    f"backtest config {source}: sell_top_k belongs to "
                    "strategy 'hold_top_k'"
                )
            if sell_top_k <= top_k:
                raise ConfigError(
                    f"backtest config {source}: sell_top_k must be above "
                    f"top_k = {top_k}; leave it out to sell at the buying "
                    "line"
                )
        max_per_group = pf.get("max_per_group")
        if max_per_group is not None:
            if isinstance(max_per_group, bool) or not isinstance(
                max_per_group, int
            ):
                raise ConfigError(
                    f"backtest config {source}: max_per_group must be an "
                    f"integer, got {max_per_group!r}"
                )
            if max_per_group < 1:
                raise ConfigError(
                    f"backtest config {source}: max_per_group must be >= 1"
                )
        group_column = str(pf.get("group_column", "sector"))
        if "group_column" in pf and max_per_group is None:
            raise ConfigError(
                f"backtest config {source}: group_column is set without "
                "max_per_group; it only names what the cap groups on"
            )

        ex = raw.get("execution", {})
        if "cost_bps" not in ex:
            raise ConfigError(
                f"backtest config {source} lacks [execution] cost_bps — "
                "transaction costs must be stated, even as an explicit 0"
            )
        cost_bps = float(ex["cost_bps"])
        if cost_bps < 0:
            raise ConfigError(f"backtest config {source}: cost_bps must be >= 0")

        window = raw.get("window", {})
        def _date(key):
            v = window.get(key)
            if v is None:
                return None
            if not isinstance(v, date):
                raise ConfigError(
                    f"backtest config {source}: window {key} must be a TOML "
                    f"date, got {v!r}"
                )
            return v

        config = cls(
            name=str(raw.get("name", "")),
            dataset_version=str(raw["dataset_version"]),
            prices_version=str(raw["prices_version"]),
            bundles=bundles,
            combine=combine,
            min_score=min_score,
            min_scores=min_scores,
            model_update=model_update,
            label_lag_days=int(signal.get("label_lag_days", 45)),
            has_sell_criteria=has_sell_criteria,
            sell_min_score=sell_min_score,
            sell_min_scores=sell_min_scores,
            sell_filters=sell_filters,
            sell_max_rank_pct=sell_max_rank_pct,
            max_staleness_days=int(signal.get("max_staleness_days", 200)),
            filters=filters,
            investability=investability,
            investability_none=investability_none,
            strategy=strategy,
            top_k=top_k,
            weighting=weighting,
            initial_cash=initial_cash,
            monthly_cash=monthly_cash,
            sell_top_k=sell_top_k,
            max_per_group=max_per_group,
            group_column=group_column,
            cost_bps=cost_bps,
            benchmark_cost_bps=float(ex.get("benchmark_cost_bps", 0.0)),
            max_quote_age_days=int(ex.get("max_quote_age_days", 0)),
            delist_after_days=int(ex.get("delist_after_days", 30)),
            fractional_shares=bool(ex.get("fractional_shares", False)),
            benchmark_expense_bps_per_year=float(
                ex.get("benchmark_expense_bps_per_year", 0.0)
            ),
            start=_date("start"),
            end=_date("end"),
            valuation_end=_date("valuation_end"),
            deposit_growth_per_year=float(
                window.get("deposit_growth_per_year", 0.0)
            ),
        )
        if config.benchmark_expense_bps_per_year < 0:
            raise ConfigError(
                f"backtest config {source}: benchmark_expense_bps_per_year "
                "must be >= 0"
            )
        if config.deposit_growth_per_year <= -1.0:
            raise ConfigError(
                f"backtest config {source}: deposit_growth_per_year must be "
                "greater than -1"
            )
        if config.max_staleness_days < 1:
            raise ConfigError(
                f"backtest config {source}: max_staleness_days must be >= 1"
            )
        if not config.name:
            config = replace(config, name=config.derived_name())
        return config

    def derived_name(self) -> str:
        return (
            f"portfolio_{self.strategy}_{self.combine}_top{self.top_k}"
            f"_{self.identity_hash}"
        )

    def _canonical_payload(self) -> dict:
        # fields added after the first release are serialized only when
        # they differ from the behavior-preserving default, so existing
        # configs keep their hashes in the trial ledger
        added = {}
        if self.min_scores:
            added["min_scores"] = dict(sorted(self.min_scores.items()))
        if self.model_update != "refit":
            added["model_update"] = self.model_update
        if self.label_lag_days != 45:
            added["label_lag_days"] = self.label_lag_days
        if self.fractional_shares:
            added["fractional_shares"] = True
        if self.benchmark_expense_bps_per_year:
            added["benchmark_expense_bps_per_year"] = (
                self.benchmark_expense_bps_per_year
            )
        # decision 84: hashed only when set, like the expense ratio
        if self.deposit_growth_per_year:
            added["deposit_growth_per_year"] = self.deposit_growth_per_year
        # each is hashed only when there is one, so configs from before
        # decision 87 (deposits) and after it (a starting sum) keep theirs
        if self.initial_cash:
            added["initial_cash"] = self.initial_cash
        if self.monthly_cash:
            added["monthly_cash"] = self.monthly_cash
        if self.sell_top_k is not None:
            added["sell_top_k"] = self.sell_top_k
        if self.max_per_group is not None:
            added["max_per_group"] = self.max_per_group
            added["group_column"] = self.group_column
        if self.has_sell_criteria:
            added["sell"] = {
                "min_score": self.sell_min_score,
                "min_scores": dict(sorted(self.sell_min_scores.items())),
                "filters": (
                    None
                    if self.sell_filters is None
                    else [f.to_table() for f in self.sell_filters]
                ),
            }
            # only when set, so [sell] sections written before the rank
            # criterion keep their hashes
            if self.sell_max_rank_pct is not None:
                added["sell"]["max_rank_pct"] = self.sell_max_rank_pct
        return {
            **added,
            "name": self.name,
            "dataset_version": self.dataset_version,
            "prices_version": self.prices_version,
            "bundles": list(self.bundles),
            "combine": self.combine,
            "min_score": self.min_score,
            "max_staleness_days": self.max_staleness_days,
            "filters": [f.to_table() for f in self.filters],
            "investability": (
                "none"
                if self.investability_none
                else [f.to_table() for f in self.investability]
            ),
            "strategy": self.strategy,
            "top_k": self.top_k,
            "weighting": self.weighting,
            "cost_bps": self.cost_bps,
            "benchmark_cost_bps": self.benchmark_cost_bps,
            "max_quote_age_days": self.max_quote_age_days,
            "delist_after_days": self.delist_after_days,
            "start": self.start.isoformat() if self.start else None,
            "end": self.end.isoformat() if self.end else None,
            "valuation_end": (
                self.valuation_end.isoformat() if self.valuation_end else None
            ),
        }

    def canonical_json(self) -> str:
        return json.dumps(
            self._canonical_payload(), sort_keys=True, separators=(",", ":")
        )

    @property
    def config_hash(self) -> str:
        return hashlib.sha256(self.canonical_json().encode()).hexdigest()[:16]

    @property
    def identity_hash(self) -> str:
        payload = self._canonical_payload()
        del payload["name"]
        blob = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(blob.encode()).hexdigest()[:8]
