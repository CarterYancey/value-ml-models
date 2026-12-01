"""Portfolio strategies: candidates + state → orders.

The engine owns time, cash flows, prices, and execution; a strategy only
decides what to do with the investable cash at a rebalance date, given
the scored, filtered, priced candidate list. That split is what makes the
harness reusable: a new portfolio-management idea (rebalancing, sell
rules, position caps) is a new `Strategy`, not a new engine.

Strategies see candidates as a DataFrame sorted by `combined_score`
descending with at least: `asset` (permaticker or benchmark symbol),
`combined_score`, `price`, and `group` when a group cap is configured.
They never see labels, and they never see the future — the engine hands
them one date at a time.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from harness.errors import ConfigError


@dataclass(frozen=True)
class Order:
    """One instruction to the engine. Buys are cash-sized (the engine
    converts to shares at the execution price, net of costs); sells are
    share-sized. `reason` lands verbatim in the trade log."""

    asset: object
    side: str  # "buy" | "sell"
    cash_amount: float = 0.0
    shares: float = 0.0
    reason: str = "rebalance"


#: the group a candidate without one is counted in
UNKNOWN_GROUP = "unknown"


def capped_top_k(
    candidates: pd.DataFrame, top_k: int, max_per_group: int | None
) -> pd.DataFrame:
    """The first `top_k` candidates in the order given, skipping a
    candidate once `max_per_group` of the picks already share its
    `group`. With no cap this is `head(top_k)`. Fewer than `top_k` rows
    come back when the groups run out, never a pick over the cap."""
    if max_per_group is None:
        return candidates.head(top_k)
    if "group" not in candidates.columns:
        raise ConfigError(
            "max_per_group is set but the candidates carry no `group` "
            "column"
        )
    groups = candidates["group"].astype(object)
    groups = groups.where(groups.notna(), UNKNOWN_GROUP)
    taken: dict = {}
    keep = []
    for idx, group in groups.items():
        if len(keep) >= top_k:
            break
        if taken.get(group, 0) >= max_per_group:
            continue
        taken[group] = taken.get(group, 0) + 1
        keep.append(idx)
    return candidates.loc[keep]


#: the `reason` of a buy that opens a position, and of one that adds to a
#: stock already held; the report reads the selection on the first only
ENTER, TOP_UP = "enter", "top_up"
#: the `reason` of a sale by `HoldTopK`
LEFT_TOP_K = "left_top_k"


def pick_weights(picks: pd.DataFrame, weighting: str) -> np.ndarray | None:
    """Target weights over one date's picks: by combined score, equally,
    or by market capitalization (`weight_basis`, the candidates'
    `exp(log_marketcap)`; a pick without one gets none). None when there
    is nothing to size on, and the cash is held."""
    if picks.empty:
        return None
    if weighting == "score":
        raw = picks["combined_score"].to_numpy(dtype=float)
        if (raw < 0).any():
            raise ConfigError(
                "weighting = 'score' needs non-negative combined "
                "scores; use weighting = 'equal' for this combine mode"
            )
    elif weighting == "marketcap":
        if "weight_basis" not in picks.columns:
            raise ConfigError(
                "weighting = 'marketcap' needs a `weight_basis` column "
                "on the candidates (the feed sets it from log_marketcap)"
            )
        raw = picks["weight_basis"].to_numpy(dtype=float)
        raw = np.where(np.isfinite(raw) & (raw > 0), raw, 0.0)
    else:
        raw = np.ones(len(picks))
    return raw / raw.sum() if raw.sum() > 0 else None


class BuyAndHoldTopK:
    """Invest all available cash across the date's top-K picks by weight
    and never sell. It is the benchmark leg (one asset), and a portfolio
    meant for a config with deposits: from a starting sum alone it buys
    the first month's picks, then only with delisting proceeds.
    `max_per_group` caps how many of one date's picks share a group
    (`capped_top_k`)."""

    def __init__(
        self, top_k: int, weighting: str, max_per_group: int | None = None
    ):
        self.top_k = int(top_k)
        self.weighting = weighting
        self.max_per_group = max_per_group

    def orders(
        self, date, candidates: pd.DataFrame, cash: float, positions: dict
    ) -> list[Order]:
        if cash <= 0 or candidates.empty:
            return []
        picks = capped_top_k(candidates, self.top_k, self.max_per_group)
        weights = pick_weights(picks, self.weighting)
        if weights is None:
            return []
        return [
            Order(
                asset=asset, side="buy", cash_amount=cash * w,
                reason=TOP_UP if positions.get(asset, 0.0) > 0 else ENTER,
            )
            for asset, w in zip(picks["asset"], weights)
            if w > 0
        ]


class HoldTopK(BuyAndHoldTopK):
    """Hold the month's top K (decision 87). At each rebalance a holding
    that is no longer among the picks (top K by combined score, after
    every screen and the group cap) is sold entirely; a holding that is
    still among them is never sold, so nothing is sold to be rebought
    and winners drift above their weight. The cash then buys the new
    picks, each towards its target weight of the whole portfolio and
    all scaled down alike when the cash falls short. What is left tops up
    holdings below their target. With fewer than K picks the weights
    spread over the picks there are; with none, the book is cash.

    `sell_top_k` is a selling line wider than the buying line (decision
    89): a holding is kept while it is among the month's first
    `sell_top_k` candidates, or no lower than the last pick when the
    group cap pushes the picks below that. A kept holding occupies one
    of the K places, so only the places left are filled, best candidate
    first, with the group cap counted over the whole book."""

    def __init__(
        self,
        top_k: int,
        weighting: str,
        max_per_group: int | None = None,
        sell_top_k: int | None = None,
    ):
        super().__init__(top_k, weighting, max_per_group)
        self.sell_top_k = None if sell_top_k is None else int(sell_top_k)

    def _keepers(self, candidates: pd.DataFrame) -> set:
        """The assets a holding may be and stay."""
        if candidates.empty:
            return set()
        picks = capped_top_k(candidates, self.top_k, self.max_per_group)
        if self.sell_top_k is None:
            return set(picks["asset"])
        line = self.sell_top_k
        if not picks.empty:
            last = int(candidates.index.get_indexer([picks.index[-1]])[0])
            line = max(line, last + 1)
        return set(candidates["asset"].head(line))

    def _book(self, candidates: pd.DataFrame, positions: dict) -> pd.DataFrame:
        """The month's target book: what is held, then the best
        candidates for the places left."""
        if self.sell_top_k is None:
            return capped_top_k(candidates, self.top_k, self.max_per_group)
        held = candidates["asset"].map(
            lambda a: positions.get(a, 0.0) > 0
        ).astype(bool)
        # held first (stable), so they take their places and their
        # group's share of the cap before any newcomer does
        ordered = pd.concat([candidates[held], candidates[~held]])
        kept = candidates[held]
        if len(kept) >= self.top_k:
            return kept
        return capped_top_k(ordered, self.top_k, self.max_per_group)

    def sell_orders(
        self, date, candidates: pd.DataFrame, held_review, positions: dict
    ) -> list[Order]:
        keep = self._keepers(candidates)
        return [
            Order(asset=a, side="sell", shares=n, reason=LEFT_TOP_K)
            for a, n in positions.items()
            if n > 0 and a not in keep
        ]

    def orders(
        self, date, candidates: pd.DataFrame, cash: float, positions: dict
    ) -> list[Order]:
        if cash <= 0 or candidates.empty:
            return []
        picks = self._book(candidates, positions)
        weights = pick_weights(picks, self.weighting)
        if weights is None:
            return []
        assets = list(picks["asset"])
        held = np.array([positions.get(a, 0.0) for a in assets], dtype=float)
        value = held * picks["price"].to_numpy(dtype=float)
        shortfall = np.maximum(weights * (cash + value.sum()) - value, 0.0)
        orders: list[Order] = []
        for mask, reason in ((held <= 0, ENTER), (held > 0, TOP_UP)):
            need = np.where(mask, shortfall, 0.0)
            if need.sum() <= 0:
                continue
            # the first group's share comes off the cash the second sees
            spend = need * min(1.0, cash / need.sum())
            orders += [
                Order(asset=a, side="buy", cash_amount=x, reason=reason)
                for a, x in zip(assets, spend)
                if x > 0
            ]
            cash = max(cash - float(spend.sum()), 0.0)
        return orders


class SellBelowCriteria(BuyAndHoldTopK):
    """A sell discipline with its own criteria: at every rebalance, any
    held position that fails the *sell criteria* is sold entirely, and
    the proceeds are spread over that month's top-K by weight.

    The distinction that defines this strategy: falling out of the
    top-K is never a sell (`HoldTopK` is the strategy that does that).
    A held stock that still clears the criteria simply stops receiving
    new shares. The engine hands `sell_orders` a
    review of the held book evaluated on the full scored cross-section
    (portfolio.signals.review_held), so the verdict is independent of
    what the buy screen and ranking selected this month. The sell
    criteria default to the buy criteria; a separate `[sell]` section
    (looser floors, different filters) makes the band explicit —
    including a stricter-than-buy band, which can sell and immediately
    rebuy: state your criteria with intent.
    """

    #: reads the config's [sell] section (the buy criteria without one)
    uses_sell_criteria = True

    def sell_orders(
        self, date, candidates: pd.DataFrame, held_review: pd.DataFrame,
        positions: dict,
    ) -> list[Order]:
        orders = []
        if held_review is None or held_review.empty:
            return orders
        for asset, row in held_review.iterrows():
            shares = positions.get(asset, 0.0)
            if shares > 0 and not row["passes_sell"]:
                orders.append(
                    Order(
                        asset=asset,
                        side="sell",
                        shares=shares,
                        reason=f"criteria:{row['sell_reason']}",
                    )
                )
        return orders


STRATEGIES = {
    "buy_and_hold": BuyAndHoldTopK,
    "hold_top_k": HoldTopK,
    "sell_below_criteria": SellBelowCriteria,
}


def build_strategy(
    name: str,
    top_k: int,
    weighting: str,
    max_per_group: int | None = None,
    sell_top_k: int | None = None,
):
    if name not in STRATEGIES:
        raise ConfigError(
            f"unknown strategy {name!r}; available: {sorted(STRATEGIES)}"
        )
    if name == "hold_top_k":
        return HoldTopK(top_k, weighting, max_per_group, sell_top_k)
    return STRATEGIES[name](
        top_k=top_k, weighting=weighting, max_per_group=max_per_group
    )
