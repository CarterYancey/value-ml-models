# Paper trading the candidate

What is carried forward to paper trading, how to produce each month's
list, and how the record will be read. Decisions 24 (the candidate), 25
(the floor), 28 to 36 of the
[first decision log](notes/2026-09-29-decisions.md), 87 and 88 of
[2026-12-01](notes/2026-12-01-decisions.md). Evidence:
[backtests to 2023](notes/2026-09-30-backtests.md),
[the run to 2026](notes/2026-10-01-out-of-sample.md),
[same-size peers and large caps](notes/2026-10-01-large-caps.md).

Nothing here is a performance claim. The figures are simulated,
cost-adjusted and selection-biased (35 backtest configurations on the
same years); paper trading is the first evidence that will not be.

## What is traded

Three paper portfolios, each from one starting sum with nothing added
later, as the backtest simulates them (decisions 87 and 88):

| | list | buys | sells |
|---|---|---|---|
| **A, hold the top ten** (the base case) | the full refit | the month's picks not yet held, towards equal weight, with the cash the sales bring | a holding is sold once it is no longer among the month's ten picks |
| **B, rank sell discipline** | the full refit | the month's ten picks, equal amounts, with the cash the sales bring | a holding is sold once it is outside the top 20% of the month's ranking, or no longer in it |
| **C, training cutoff** | the forest trained before 2021-01-01 | as A | as A |

A pick that stays in the list is not sold, trimmed or rebought. A and C
differ only in the forest. Both are kept as inference models until one
is clearly better or it is confirmed that the cutoff makes no
difference. Their lists differed in one pick of ten in November 2026, so
they are compared on the picks that differ, with the number of such
picks stated; a handful of differing picks settles nothing.

## The three models, and what "momentum" and "return on capital" are

The picks come from three rankings of the same stocks, averaged. Only
the first is a trained model. The other two are single columns of the
dataset wrapped as "models" (`rank_factor`: no parameters are learned,
the score is the column), so that the backtest, `vml-eval` and
`vml-predict` can treat all three alike and combine them by rank.

| leg | config | what it is | what it contributes |
|---|---|---|---|
| **the forest** | `experiments/forest_nonloser_dd30_3y_v141.toml` | a random forest on the 112 rank columns, trained to predict "not a loser" (`fwd_3y_cagr >= 0 & fwd_3y_max_drawdown_from_entry < 0.3`) | few losers, shallow falls. Walk-forward p@20 0.79 against a base rate of 0.39; holdout (look 1 of 1) 0.65, top 50 0.73, against 0.38 |
| **momentum** | `experiments/factor_mom_12_2_3y_v141.toml` | the column `mom_12_2_rank`: the stock's return over the past twelve months leaving out the latest, ranked against the other stocks; highest first | the winners the forest gives up. Useless alone (the worst factor on the screen) |
| **return on capital** | `experiments/factor_roc_greenblatt_3y_v141.toml` | the column `roc_greenblatt_rank`: operating profit over the capital the business employs (Greenblatt's definition), ranked; highest first, a stock without one last | quality; and it is what moves the picks out of utilities and real estate (35% of the forest's own picks, 1% of the blend's) |

`vml-predict` given one bundle ranks today's stocks by that model, as
it always has. Given several, it ranks the stocks on each and writes
one list ordered by the **mean of the ranks**: that list is the
blend. So `vml-predict <forest> <momentum> <return-on-capital> ...`
means "the three bundle directories".

## The rule

Each month, on the stocks with `dollar_volume_3m_rank >= 0.2` (the
least-traded fifth is left out; Carter's choice of floor, decision
25): rank them on each of the three legs, average the three ranks,
walk down the list and take the first ten, skipping a stock once two
of the picks already share its sector. Each has a target of a tenth of
the portfolio.

## Once: build the four deployment bundles

A deployment bundle is the config's model refit on every labeled row
(`docs/deployment.md`). Bundles are git-ignored and do not travel with
the repository, so build them where the paper trading runs:

```sh
uv run vml-train-deploy experiments/forest_nonloser_dd30_3y_v141.toml     # about a minute: A and B
uv run vml-train-deploy experiments/forest_nonloser_dd30_3y_v141.toml --train-end 2021-01-01   # C
uv run vml-train-deploy experiments/factor_mom_12_2_3y_v141.toml          # seconds: nothing is fitted
uv run vml-train-deploy experiments/factor_roc_greenblatt_3y_v141.toml
```

Each prints its bundle directory
(`experiments/models/<name>_deployment_<run id>`). The forest is
deterministic for its seed. The momentum and return-on-capital bundles
serve all three portfolios. docs/deployment.md describes the training
cutoff (`--train-end`), and the November 2026 lists under two cutoffs are
in the [note of 2026-11-25](notes/2026-11-25-training-cutoff.md). Refit
both forests
when a new dataset version arrives, and at least once a year: the
backtest's forest is
refit every year end, on the rows whose three-year outcome is known
by then.

## Each month: the list

1. Get the inference dataset from upstream (`make inference`:
   `data/datasets/inference_<date>/`). Check `manifest.json`: `as_of`
   is the day you expect and `rows_with_stale_price` is small
   (data/manual.md §9).
2. Produce the list:

   ```sh
   uv run vml-predict \
       experiments/models/forest_nonloser_dd30_3y_v141_deployment_<id> \
       experiments/models/factor_mom_12_2_3y_v141_deployment_<id> \
       experiments/models/factor_roc_greenblatt_3y_v141_deployment_<id> \
       data/datasets/inference_<date> \
       --filter "dollar_volume_3m_rank >= 0.2" --pick 10 --max-per-group 2
   ```

   It prints the ten picks and writes the full ranking to
   `predictions/` with a `pick` column (1 to 10), the sector, and each
   leg's rank and score. The candidate buys equal amounts, so it needs
   no weights. A portfolio that weights its picks adds
   `--weighting equal|marketcap`, which writes a `weight` column
   (docs/deployment.md). The sidecar `.meta.json` records the bundles,
   the filter and the rule.
   Then run the same command with the cutoff forest's bundle in place
   of the first one and an `--output` of its own: that is C's list.
3. **Portfolio A:** sell every holding that is not among the month's
   ten picks. With the cash, buy the picks not yet held, each towards a
   tenth of the portfolio, on the next trading day. If cash is left, add
   to the holdings below a tenth. Expect most months to trade nothing
   and about seven of ten names to change when a new quarter's snapshots
   arrive (decision 87). Keep the CSV: it is the record of what was
   chosen and why.
4. **Portfolio B:** for every stock already held, find its row in the
   full ranking. Sell it if it is not in the file, or if its position
   (row number divided by the number of rows) is beyond 0.20. Spread the
   proceeds equally over the month's ten picks.
5. **Portfolio C:** as A, from C's list. Note each month which picks
   differ from A's.

6. **What the picks resemble** (optional, for reading the list):

   ```sh
   uv run vml-analogues <the same three bundles> data/datasets/inference_<date> \
       --filter "dollar_volume_3m_rank >= 0.2" --pick 10 --max-per-group 2
   ```

   For each pick it lists the fifteen historical stocks the models
   treated most alike (the same forest leaves, the same momentum and
   return on capital), when that was, and what they went on to do
   over one and three years. It explains a pick; it does not estimate
   it: the forest was fitted on those rows (docs/deployment.md).

The backtest buys on the first trading day of the month with 35 bps
a side. Use fractional shares, or an amount per pick well above the
share prices (the old template, at 100 a pick, filled only 64 to 87 of
120 whole-share orders a year after 2020).

## The dataset of record (2026-11-24)

The three configs above end in `_v141`: they are the October configs
with `dataset_version = "dataset_v1.4.1"` and nothing else changed
(decision 55). The October configs without the suffix trained on
`dataset_v1.4`, a build that was replaced on 2026-11-23 and is no
longer the dataset of record. When upstream ships a new version or
patch, copy the three configs again with the new version and refit
the bundles; never edit a config that has run.

## Checked end to end (2026-11-24): the November 2026 list

The three deployment bundles were refit on `dataset_v1.4.1`
(1,395,705 labeled rows, effective size 48,281) and `vml-predict` ran
with the flags above on `inference_2026-11-20` (3,716 rows, 15 with a
stale price, 2,973 above the floor). The ten picks by mean rank, at
most two per sector: RPRX, KO, EBAY, CHD, SAIC, V, HAS, NDSN, WAB, PSX.
The full ranking and its sidecar are
`predictions/inference_2026-11-20__multi__forest_nonloser_dd30_3y_v141__factor_mom_12_2_3y_v141__factor_roc_greenblatt_3y_v141.csv`
and `.csv.meta.json` on the lab branch `claude/lab-2026-11-24`, and
the list is in the session note
([2026-11-24](notes/2026-11-24-v141-and-size-band.md), section 7).
One of the ten (RPRX) was in the August dry run's top 10 and four were
in its top 50; the August list came from a different quarter's
snapshots and a forest trained on the old build.

## Checked end to end (2026-10-01)

The three deployment bundles were built in the sandbox
(1,387,763 labeled rows, effective size 47,994) and `vml-predict` was
run with the flags above on the cross-section the backtest saw on
2026-08-03 (each stock's latest completed-quarter snapshot; 3,057
stocks after the floor, the backtest's own count). Nine of its ten
picks are the backtest's ten for that month (JCI, GOOGL, JNJ, EA, CW,
RPRX, AAPL, ESE, FTI; CAT where the backtest had PH). The one
difference is the forest: the deployment fit has seen more rows than
the backtest's year-end refit for 2026. This was a check of the path,
not a list to trade: a real run needs a real inference dataset, whose
ranks are taken fresh over that day's stocks.

## What it has shown

**Under the old template** (decision 87): 35 bps a side, 1,000 a month
added, and an A that never sold. These figures are not those of the
portfolios above, which have not been simulated yet, and are kept as the
record of why the candidate was chosen:

| | 2005–2020, a year | 2021 to 2026-08 | whole period | worst drawdown | final value on 260,000 |
|---|---|---|---|---|---|
| SPY, same deposits | 9.4% | 15.4% | 10.9% | −52.9% | 1,326,084 |
| A, buy and hold | 12.7% | 7.3% | 11.3% | −41.4% | 1,193,902 |
| B, sell discipline | 13.6% | 7.6% | 12.0% | −39.6% | 1,344,630 |

- 2005–2020: ahead of SPY by 3.3 (A) and 4.2 (B) points a year, in
  both halves (the dollar-floor version was repeated on three forest
  seeds); per buy, +2.5 points a year over three years, 61% of buys
  beating SPY, 20% losing money; against stocks of their own size,
  +4.6 and +5.9 points a year in the two halves.
- 2021–2026: behind SPY in five of six years (2022: ahead by 3.2
  points; 2024 to 2026: behind by 9 to 14). The buys of 2021–23
  trailed SPY by 11 to 17 points a year over three years, were about
  level with stocks of their own size (−1.6 points a year), and 32%
  to 41% lost money.
- The forest on the sealed holdout (2021–23 snapshots): top 20 a year
  right 0.65 of the time, top 50 0.73, base rate 0.38.

## The assumption it is traded under, and what would count against it

Carter's working assumption (decision 36): 2021–26 is a bubble led by
stocks that fail a value investor's test; a value strategy trails
through it and leads again during and after the correction. The
support and the limits are in decision 35: on 1999–2004 a stand-in
for the candidate led by 9 points a year for the buys of 2000–02;
the years in which that bubble grew are before the data.

So that the paper record can be read against something written
beforehand:

- *Expected under the assumption, while the market keeps rising as it
  has:* trailing SPY by something like the 9 to 14 points a year of
  2024–26, with the picks' share of losers staying well under the
  average stock's and their lead over same-size stocks near zero.
- *Expected in a correction:* ahead of SPY, by more than in 2022
  (+3.2 points) and towards 2008 (+11.4), and ahead of same-size
  stocks.
- *What would count against it:* a fall of 20% or more in SPY through
  which the portfolios are not ahead of it; or the picks losing money
  as often as stocks of their own size for a year or more (2021–23:
  22% of the forest's picks against 34% of their peers).

Read the record on three things, in this order: the picks against
stocks of their own size (`vs_peers`: selection), the share of picks
losing money, and the portfolios against SPY.

## Reproduce the evidence

These are old-template configs, which the engine refuses since decision
87. They reproduce at the git SHA in their promoted reports.

```sh
uv run vml-run experiments/forest_nonloser_dd30_3y.toml          # the fold bundle, about 5 min
uv run vml-run experiments/factor_mom_12_2_3y.toml
uv run vml-run experiments/factor_roc_greenblatt_3y.toml
# point `bundles` in the portfolio configs at the three directories, then
uv run vml-backtest experiments/portfolios/bt_nonloser_mom_roc_top10_cap2_rankfloor_to2026.toml         # A
uv run vml-backtest experiments/portfolios/bt_nonloser_mom_roc_top10_cap2_rankfloor_sell20_to2026.toml  # B
```

Promoted reports: `reports/promoted/` (`forest_nonloser_dd30_3y`,
`factor_mom_12_2_3y`, `factor_roc_greenblatt_3y`, and the two
backtests `bt_nonloser_mom_roc_top10_cap2_rankfloor_to2026_*` and
`..._sell20_to2026_*`). The backtest reports print each year's buys
against all candidates and against same-size peers.
