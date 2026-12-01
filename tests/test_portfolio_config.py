"""Backtest config schema: required explicitness (costs, investability),
validation, and identity hashing."""

from pathlib import Path

import pytest

from harness.errors import ConfigError
from portfolio.config import BacktestConfig, FilterSpec


def _raw(**overrides) -> dict:
    raw = {
        "name": "bt",
        "dataset_version": "dataset_v0.0-test",
        "prices_version": "prices_v0.0-test",
        "bundles": ["experiments/models/x_run"],
        "investability": "none",
        "execution": {"cost_bps": 20.0},
    }
    raw.update(overrides)
    return raw


def test_minimal_config_parses():
    config = BacktestConfig.from_dict(_raw())
    assert config.combine == "product"
    assert config.top_k == 25
    assert config.investability_none
    assert config.cost_bps == 20.0


def test_cost_bps_is_required():
    with pytest.raises(ConfigError, match="cost_bps"):
        BacktestConfig.from_dict(_raw(execution={}))


def test_investability_must_be_stated():
    raw = _raw()
    del raw["investability"]
    with pytest.raises(ConfigError, match="investability"):
        BacktestConfig.from_dict(raw)


def test_investability_filters_parse():
    config = BacktestConfig.from_dict(
        _raw(
            investability=[
                {"column": "dollar_volume_3m", "op": ">=", "value": 1e5}
            ]
        )
    )
    assert not config.investability_none
    assert config.investability[0].describe() == "dollar_volume_3m >= 100000.0"


def test_score_weighting_refuses_mean_rank():
    with pytest.raises(ConfigError, match="mean_rank"):
        BacktestConfig.from_dict(
            _raw(
                signal={"combine": "mean_rank"},
                portfolio={"weighting": "score"},
            )
        )


def test_model_update_and_min_scores_parse():
    config = BacktestConfig.from_dict(
        _raw(
            signal={
                "min_score": 0.5,
                "min_scores": {"some_bundle": 0.8},
                "model_update": "frozen",
                "label_lag_days": 30,
            }
        )
    )
    assert config.min_scores == {"some_bundle": 0.8}
    assert config.model_update == "frozen"
    assert config.label_lag_days == 30
    with pytest.raises(ConfigError, match="model_update"):
        BacktestConfig.from_dict(_raw(signal={"model_update": "hope"}))
    with pytest.raises(ConfigError, match="min_scores"):
        BacktestConfig.from_dict(_raw(signal={"min_scores": [0.8]}))


def test_new_fields_keep_old_hashes_at_defaults():
    # a config predating model_update/min_scores/fractional_shares must
    # hash identically to one that states the defaults explicitly
    plain = BacktestConfig.from_dict(_raw())
    explicit = BacktestConfig.from_dict(
        _raw(
            signal={"model_update": "refit", "label_lag_days": 45},
            execution={"cost_bps": 20.0, "fractional_shares": False},
        )
    )
    assert plain.config_hash == explicit.config_hash
    frozen = BacktestConfig.from_dict(_raw(signal={"model_update": "frozen"}))
    assert frozen.config_hash != plain.config_hash


def test_filter_op_validation():
    with pytest.raises(ConfigError, match="op"):
        FilterSpec.from_table(
            {"column": "x", "op": "~", "value": 1}, "<t>", "[[filters]]"
        )
    with pytest.raises(ConfigError, match="numeric"):
        FilterSpec.from_table(
            {"column": "x", "op": ">", "value": "abc"}, "<t>", "[[filters]]"
        )


def test_derived_name_and_hash_track_content():
    raw = _raw()
    del raw["name"]
    a = BacktestConfig.from_dict(raw)
    raw_b = _raw(portfolio={"top_k": 10})
    del raw_b["name"]
    b = BacktestConfig.from_dict(raw_b)
    assert a.name.startswith("portfolio_hold_top_k_product_top25_")
    assert a.name != b.name
    assert a.config_hash != b.config_hash
    # deterministic: the same content re-parses to the same identity
    raw_again = _raw()
    del raw_again["name"]
    assert BacktestConfig.from_dict(raw_again).config_hash == a.config_hash


def test_group_cap_parses_and_is_off_by_default():
    assert BacktestConfig.from_dict(_raw()).max_per_group is None
    config = BacktestConfig.from_dict(
        _raw(portfolio={"max_per_group": 2, "group_column": "industry"})
    )
    assert config.max_per_group == 2
    assert config.group_column == "industry"
    assert BacktestConfig.from_dict(
        _raw(portfolio={"max_per_group": 1})
    ).group_column == "sector"


def test_group_cap_validation():
    for bad in (0, -1, 1.5, True, "2"):
        with pytest.raises(ConfigError, match="max_per_group"):
            BacktestConfig.from_dict(_raw(portfolio={"max_per_group": bad}))
    with pytest.raises(ConfigError, match="group_column"):
        BacktestConfig.from_dict(_raw(portfolio={"group_column": "sector"}))


def test_group_cap_changes_the_hash_only_when_set():
    base = BacktestConfig.from_dict(_raw())
    assert "max_per_group" not in base.canonical_json()
    capped = BacktestConfig.from_dict(_raw(portfolio={"max_per_group": 2}))
    assert capped.config_hash != base.config_hash
    other = BacktestConfig.from_dict(_raw(portfolio={"max_per_group": 1}))
    assert other.config_hash != capped.config_hash


def test_contributions_are_an_option_off_by_default():
    """Decision 91: deposits and buy_and_hold stay available, and neither
    kind of config changes its hash because the other kind exists."""
    base = BacktestConfig.from_dict(_raw())
    assert base.monthly_cash == 0.0 and base.initial_cash > 0
    zero = BacktestConfig.from_dict(_raw(portfolio={"monthly_cash": 0}))
    assert zero.config_hash == base.config_hash
    assert "monthly_cash" not in base._canonical_payload()

    # a config from before decision 87 starts with nothing
    old = BacktestConfig.from_dict(
        _raw(portfolio={"monthly_cash": 1000.0, "strategy": "buy_and_hold"})
    )
    assert (old.monthly_cash, old.initial_cash) == (1000.0, 0.0)
    assert "initial_cash" not in old._canonical_payload()
    both = BacktestConfig.from_dict(
        _raw(portfolio={"monthly_cash": 1000.0, "initial_cash": 5000.0})
    )
    assert (both.monthly_cash, both.initial_cash) == (1000.0, 5000.0)
    growing = BacktestConfig.from_dict(
        _raw(portfolio={"monthly_cash": 1000.0, "strategy": "buy_and_hold"},
             window={"deposit_growth_per_year": 0.03})
    )
    assert growing.config_hash != old.config_hash


def test_a_run_needs_money_and_no_negative_deposit():
    for portfolio in (
        {"initial_cash": 0}, {"initial_cash": 0, "monthly_cash": 0},
        {"initial_cash": -1, "monthly_cash": 10}, {"monthly_cash": -5},
    ):
        with pytest.raises(ConfigError, match="_cash"):
            BacktestConfig.from_dict(_raw(portfolio=portfolio))


def test_every_tracked_portfolio_config_loads():
    """A config that ran under an earlier template stays runnable."""
    root = Path(__file__).resolve().parents[1]
    tracked = sorted((root / "experiments" / "portfolios").glob("*.toml"))
    assert tracked
    for path in tracked:
        BacktestConfig.from_file(path)


def test_benchmark_expense_hashes_only_when_set():
    plain = BacktestConfig.from_dict(_raw())
    fee = {"cost_bps": 20.0, "benchmark_expense_bps_per_year": 9.0}
    zero = {"cost_bps": 20.0, "benchmark_expense_bps_per_year": 0.0}
    assert BacktestConfig.from_dict(_raw(execution=zero)).config_hash == (
        plain.config_hash
    )
    assert BacktestConfig.from_dict(_raw(execution=fee)).config_hash != (
        plain.config_hash
    )
    with pytest.raises(ConfigError, match="benchmark_expense"):
        BacktestConfig.from_dict(
            _raw(execution={**fee, "benchmark_expense_bps_per_year": -1.0})
        )


def test_selling_line_parses_and_hashes_only_when_set():
    base = BacktestConfig.from_dict(_raw(portfolio={"top_k": 10}))
    assert base.sell_top_k is None and base.initial_cash == 10_000.0
    assert "sell_top_k" not in base.canonical_json()
    wide = BacktestConfig.from_dict(
        _raw(portfolio={"top_k": 10, "sell_top_k": 30})
    )
    assert wide.config_hash != base.config_hash
    for bad in (10, 5, True, 30.0):
        with pytest.raises(ConfigError, match="sell_top_k"):
            BacktestConfig.from_dict(
                _raw(portfolio={"top_k": 10, "sell_top_k": bad})
            )
    with pytest.raises(ConfigError, match="hold_top_k"):
        BacktestConfig.from_dict(
            _raw(portfolio={"strategy": "sell_below_criteria", "top_k": 10,
                            "sell_top_k": 30})
        )
