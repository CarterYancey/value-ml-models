# Decision log of 2026-12-01

This file continues [the decision log of 2026-11-26](2026-11-26-decisions.md).
The numbering continues, and the rules in the header of
[the first log](2026-09-29-decisions.md) still hold: one numbered entry
per decision, newest last, with the reason and what it rests on.

**This file holds the decisions made on 2026-12-01 and no others.** A
decision made on another day goes in a file named after that day
(decision 91.3; [agents.md](../agents.md), "The decision log").

### 87. The backtest has no contributions: one starting sum, and a portfolio that holds the month's top N

*Asked by Carter, 2026-12-01.* Carter proposed removing the continual
contributions from the simulation: the return calculation becomes
simpler, the deposit schedules of decision 84 are not needed, and the
contradiction between decision 72 (the CAGR is the metric of record) and
decision 85.1 (the rule judges on time-weighted return) goes away.

*What had to be decided with it.* The contributions were also what paid
for every purchase. `buy_and_hold` spent all its cash each month and
never sold, so with one starting sum it would have bought one month's
picks in 2005 and held them to 2026. Four ways to fund the monthly buys
were put to Carter before any of them was run, so that the choice was
not made on returns. Carter chose none of them as written and gave the
rule: sell only the picks that fall out of the top N, since there is no
point selling a stock to rebuy it, and weight each month's top N
equally.

*Decided:*

1. **One starting sum.** Both legs start with `[portfolio]
   initial_cash` (default 100,000) on the first trading day and receive
   nothing more. The last valuation date does not trade. A run then has
   one return: the final value over the starting sum, annualized. That
   is the CAGR, it equals what the time-weighted return would be, and it
   ranks the legs as the final value does. It stays the metric of record
   (decision 72), now without XIRR.
2. **The strategy is `hold_top_k`.** On each rebalance date:
   - a holding that is no longer among the month's picks (the top K by
     combined score, after every screen and the sector cap) is sold;
   - a holding that still is, is neither sold nor trimmed, so its weight
     drifts;
   - the cash buys the new picks, each towards its target weight of the
     whole portfolio, all scaled down alike when the cash falls short;
   - what is left tops up holdings below their target.

   The target weights are equal, by score or by market capitalization,
   as before. `sell_below_criteria` stays, for the rank sell discipline.
   `buy_and_hold` is refused, because without contributions it never
   buys again. My reading of "an equal weight of each month's top N" is
   that it sets the targets; holdings that stay are not trimmed back to
   it, because trimming would be selling part of a stock that has not
   left the list.
3. **The portfolio rule of 85.1 reads on CAGR.** An arm is carried to
   three seeds and proposed to Carter when, over 2005 to 2020, it beats
   SPY on CAGR and on worst drawdown and its buys pass the screen rule
   of 74.4 against the control. Every report and ledger row now gives
   both figures through 2020 and from 2021 (`cagr_to_2020`,
   `cagr_from_2021`, ...). The five deposit schedules leave the rule and
   the report. Items 1 and 2 of decision 84 are withdrawn, and item 3
   (the benchmark's expense ratio) stays.
4. **Reports written before this decision are not comparable with later
   ones** and are not regenerated. They measured another strategy as
   well as another cash flow: about 360 holdings bought with deposits
   and never sold, against about ten at a time. "The candidate, E10 and
   E11 pass the rule" is a statement about the old template. Whether
   they pass under this one is open until they are run.
5. **Old configs are refused, not translated.** `monthly_cash`,
   `deposit_growth_per_year` and `buy_and_hold` raise an error naming
   this decision. A config that has run is never edited; a new run gets
   a copy under a new name.
6. **A wish for later, recorded and not built.** With a well-calibrated
   model Carter would buy only above a confidence (say 0.75) and cap any
   stock at a share of the portfolio (say 5%), so that ten qualifying
   stocks would leave half the portfolio in cash, and later picks would
   be bought with that cash. The score floor exists (`min_score`). The
   cap does not, and without it a thin list takes the whole portfolio.
   It is in TODO.md. Decision 46 found calibration across years out of
   reach with the present inputs, and the score level highest at market
   tops, so the wish waits on a model that does not
   exist yet.

*Measured, on recorded picks and without reading a return.* The monthly
list changes almost only when a new calendar quarter's snapshots arrive,
in January, April, July and October. At those dates about seven of the
candidate's ten picks change, and in the other months almost none do. In
the fractional-share run on `dataset_v1.4`, under the earlier floor of
100,000 a day (`bt_nonloser_mom_roc_top10_cap2_frac`, 192 months, ten
picks in every one), 28 names a year left the list. On
`dataset_v1.5.1` with the rank floor
(`bt_nonloser_mom_roc_top10_cap2_rankfloor_v151`) the count is 39, which
is too high because whole-share orders that did not fill read as names
that left. The comparison is of the trade logs, so it is the list a
portfolio could buy, not the full ranking. E11's list of 50 on
`dataset_v1.4.1` lost about 70 names a year.

*What that implies (arithmetic, not a run).* At equal weights and 35
basis points a side, 28 replacements a year in a ten-stock portfolio
cost about 28 x 10% x 0.70% = 2.0% of the portfolio a year, and a stock
is held about four months, where the label looks three years ahead. The
old template paid the cost once. E11's figure by count is about 1.0% a
year, and less by weight if the names that leave are the smaller ones,
which was not measured. Decision 82 saw a looser rule (sold once outside
the top 20%) churn E11 into 60% of SPY's money. The cost is a prediction
for the first run. If it holds, the first thing to try is a wider line
for selling than for buying (buy the top 10, sell once outside the top
30, say), which is Carter's rule with a second number; it is put to
Carter in decisions.md.

*Not done:* no backtest was run under the new engine. The tests cover
the accounting and an end-to-end run on the miniature dataset. No
holdout look, no deployment.

### 88. Carter's answers to the questions in decisions.md

*What happened (2026-12-01).* Carter answered five of the questions
under "Waiting on Carter". The time-weighted return or CAGR question is
answered by decision 87.

*Decided:*

1. **The larger-half filter is rejected** (decision 58). Carter's
   reason: the filter earns more only because a few very large companies
   account for the market's growth in an unusual period, which is a
   bubble that will burst. The measurement of decisions 57 and 58
   stands; the candidate does not change.
2. **Paper trading runs the forest with and without a training cutoff**
   (decision 60), until one is clearly better or it is confirmed that
   the cutoff makes no difference. Paper trading must use the models
   that inference will use, so both are kept as inference models. The
   cutoff list becomes paper portfolio C, which differs from A only in
   its forest. Two dates were on the table. C uses 2021-01-01, the one
   the note of 2026-11-25 proposed for a portfolio C; Carter said "both"
   and did not name the date, so it can still be changed. Both forests
   are already built (runs `1f8d8f9061c7` and `78618ab2b645`). The two
   lists differed in one pick of ten in November, so the comparison will
   gather evidence slowly: it is read on the picks that differ, and
   their count is stated with it.
3. **No price floor** in the investability filter (decisions 71.3,
   73.3). The volume floor is enough.
4. **The caveat of decision 70.1 stays beside decision 85.1.** A
   portfolio is judged mainly on 2005 to 2020, on the ground that 2021
   to 2026 is a bubble. That ground is an assumption, and judging on
   those years remains open to challenge. A model that does well on both
   periods is still the ideal, so both are measured and reported for
   every portfolio.
5. **Paper portfolio A follows the new rule.** The paper portfolios must
   be what the backtest simulates, so A now holds the month's ten picks
   and sells one when it leaves the list; B keeps the rank sell
   discipline as its wider selling line. Each starts with one sum. The
   earlier "A, buy and hold" has no backtest any more.

*Still with Carter:* the F50 portfolio (71.1), the upstream requests,
the two rules for other model families (36), and the wider selling line
of decision 87.

### 91. Contributions stay available; a log file per day; a second model that sells

Decisions 89 and 90, made earlier the same day, are on the lab branch
and come in with its results.

*What Carter said (2026-12-01), on reading the change of decision 87:*
the contributions and `buy_and_hold` need not leave the code; the
project stays backwards compatible, since these may be tested again, and
a config should accept every strategy implemented so far, with
`monthly_cash` set to 0 for a run like today's. "Where the project
stands" needs no date. Decisions belong in a file marked with the day
they were made. And an idea for later, item 4.

*Decided:*

1. **Nothing implemented is refused.** Item 5 of decision 87 is
   withdrawn. `buy_and_hold`, `monthly_cash`, `deposit_growth_per_year`
   and the schedule table are back. `monthly_cash` defaults to 0, so the
   template of decision 87 is the default and the rest of that decision
   stands: deposits are an option, not the template of record. A config
   that states `monthly_cash` and no `initial_cash` was written before
   decision 87 and starts with no sum. A config may have both. This is
   also the rule for what is built next: a new strategy is added beside
   the earlier ones, and a setting is turned off by its default, not
   removed.
2. **The two kinds of run stay apart.** A run with deposits reports the
   money-weighted CAGR and the time-weighted return, logs them under the
   old names (`mwr_annualized`, `twr_cagr`), buys SPY on every deposit,
   trades on the last date and counts every buy in the buy tables, as it
   did before. A run without them logs `cagr`. Each is compared only
   with its own kind (decision 87.4).
3. **A decision log file holds the decisions of one day**, and its name
   is that day. Decisions 87 and 88 had been appended to the file of
   2026-11-26 and are moved here with their text unchanged. "Closed" and
   the length limit of 1,500 lines are no longer what starts a new file;
   the date is. findings.md carries no dates in "Where the project
   stands": it is always current, and the decisions, notes and commits
   say when it changed.
4. **An idea for later, recorded and not built: a second model that
   sells.** In place of a selling line, a model trained to predict
   bankruptcies or crashes would sell a holding that ranks in its top K,
   even when the stock is still in the top N of the buying model. The
   design questions are in TODO.md, "Backtest engine". Nothing is run on
   it now.

*Checked.* All 53 portfolio configs with deposits that the ledger holds
runs of, and the 94 without, load and keep their config hash. On 60
random markets (`buy_and_hold` and `sell_below_criteria`, whole and
fractional shares, flat and growing deposits, delistings) the engine
before decision 87 and this one give identical values, trades, returns
and schedule tables, to the last bit. No recorded run has been repeated
on real data.
