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

### 89. The reference portfolios under the new template: the grid, how it is read, and the predictions

*What happened (2026-12-01).* Carter read decisions 87 and 88 and said:
a wider selling line is a good idea; 2021-01-01 is the right cutoff for
paper portfolio C; run step 0 of next-steps.md, from a starting sum of
10,000, with freedom to try different N and selling lines; SPY is
bought once and never sold or rebalanced.

*Decided, before any run:*

1. **Engine amendments.** `sell_top_k` is the selling line: a holding is
   kept while it is among the month's first `sell_top_k` candidates (or
   no lower than the last pick, when the sector cap pushes the picks
   below that). It keeps one of the N places and only the places left
   are filled. SPY is bought once in fractional shares. The default
   starting sum is 10,000. A backtest now reads only the columns it
   uses.
2. **Common settings.** `dataset_v1.5.1`, `prices_v1.0`, 10,000, 35
   basis points a side, floor `dollar_volume_3m_rank >= 0.2`, January
   2005 to 2026-08-21, fractional shares (10,000 split over ten or fifty
   stocks at adjusted prices cannot be filled in whole ones), forest
   refit at each year end after 2020, seed 23. The sector cap of the
   candidate scales with N: N/5 (2 of 10, 4 of 20, 6 of 30, 10 of 50).
3. **The arms, 30 runs.** Baselines without a model: B1, every stock in
   the floor, equal weights; E1, the top decile by market
   capitalization, cap-weighted. Baselines with one ranking, N = 10:
   momentum, return on capital, the forest, each at lines 10 and 30.
   The candidate C: N in 10, 20, 30, 50 at lines N, 3N and 10N, and N =
   10 at line 600 (about the top 20%, the old sell discipline). E10
   (N = 50) at lines 50, 100, 200. E11 (N = 50) at 50, 75, 100, and N =
   25 at 25, 50, 100.
4. **How it is read.** Arms are compared on 2005 to 2020 only, on CAGR
   and worst drawdown against SPY; 2021 to 2026 is printed beside it and
   chooses nothing (85.1, and agents.md item 6). The screen part of the
   portfolio rule is a property of the ranking, not of N or the line,
   and stands from the control's record. The result of a line is read as
   a trend across N, not as the best cell of a grid of 30: the best of
   30 is selection-biased. One line per structure is carried: the one
   with the best 2005 to 2020 CAGR averaged over the N tried.
   Each half (2005 to 2012, 2013 to 2020) is read for it.
5. **Then seeds.** The forest is trained at seeds 232 and 1776 on
   `dataset_v1.5.1`. For C, E10 and E11 the exact line and the carried
   line run at both seeds (12 runs). A difference between lines smaller
   than the spread over seeds is not a difference.
6. **Predictions.** (a) SPY earns 9% to 10% a year in 2005 to 2020 and
   its worst drawdown is close to -53%. (b) C at N = 10, line 10, turns
   over 250% to 320% a year and pays about 2% of the portfolio a year in
   costs. (c) It earns less than SPY plus 3 points over 2005 to 2020,
   the lead of the old template, because of (b). Rival: the fresh picks
   earn more than they cost. (d) A wider line raises C's CAGR up to
   about 3N and cuts turnover by more than half; at 10N the gain is
   gone or smaller, as picks go stale. Rival: CAGR falls with every
   widening, and the rankings decay within a quarter. (e) A larger N has
   a shallower drawdown and a smaller lead. (f) E1 is within a point a
   year of SPY in 2005 to 2020. (g) E10 and E11 beat SPY on both clauses
   at every line. (h) B1 has a deeper drawdown than SPY.
7. **A first run measures memory and time** before the chain starts. Not
   done: no holdout look, no deployment, no promotion before the seeds
   are read.

### 90. The grid of decision 89 read once, and the runs that test what it seems to say

*What happened (2026-12-01).* The 30 runs completed. Read on 2005 to
2020 at seed 23 (SPY 9.41%, worst drawdown -52.9%): the candidate at the
exact line earned 6.3% (N = 10), 8.4% (20), 9.6% (30) and 10.8% (50);
at 10N it earned 10.2%, 12.0%, 11.8% and 13.3%. The rule of 89.4 carries
10N for C (mean 11.8% against 8.8% at N and 10.4% at 3N), line 200 for
E10, and 2N for E11. C's N = 10, line 600 arm earned 17.0%, five points
above any other C arm. A replay found that SHW, IDXX and DPZ made
about half of its gain, and that E11 at N = 25 reached 46% of the
portfolio in one stock, with Apple its largest gainer. Looking at those
figures is what prompted items 2 and 3, so they are tests of a reading
already formed.

*Checked first.* The first run was replayed from its trade log and the
raw price panel without the engine: the same final value to the cent,
fills at the panel's prices, and all 1,342 buys of the old v1.5.1 run to
2020 in the new book on the same dates. The low exact-line figure is not
an engine fault. A read of its entries: behind SPY by 0.4 and 0.5 points
after 1 and 3 months, ahead by 0.4, 1.9 and 6.8 after 6, 12 and 36
(total return, not a year; 2005 to 2020). Hypothesis: the ranking pays
at the horizon it was trained on, and the exact line sells before that.

*Decided, before these runs:*

1. **Seeds 232 and 1776** of the forest on `dataset_v1.5.1`, for C at
   all four N at lines N and 10N and at N = 10, line 600; E10 at 50 and
   200; E11 at N = 50 (50, 100) and N = 25 (25, 50). 30 runs.
2. **The start month.** A slow portfolio keeps the list of the month it
   began in. Starts on 2005-04-01, 2005-07-01, 2005-10-01 and 2006-01-01
   for C (N = 10 at 100 and 600, 20 at 200, 30 at 300, 50 at 500), E10 at
   200, E11 (50 at 100, 25 at 50), the forest at N = 10 line 30, and E1.
   40 runs. Each is read as excess CAGR over SPY from the same start to
   the end of 2020. The spread over starts is the noise a single start
   carries.
3. **The limit of the trend.** C at line 10000 (a holding is sold only
   when it stops being a candidate) for all four N, and line 600 for N =
   20, 30, 50. 7 runs. If "hold on longer" is the whole gain, the limit
   equals the best line and the selling rule adds nothing: the result is
   the 2005 list, held.
4. **Predictions.** (a) The seed spread is under 1 point a year for E10
   and E11 and 1 to 3 points for C at N = 10. (b) Over starts, C at N =
   10 line 600 ranges over 5 points a year or more and its mean excess
   falls below +5 (seed 23, first start: +7.6). (c) C at N = 50 line 500
   ranges less than 2 points and stays ahead of SPY at every start. (d)
   The limit is below line 10N at N = 50 and above it at N = 10, at high
   concentration. (e) E1's excess stays about +1. Rival to (c): the first
   start was lucky and the mean excess is near zero.
5. **The count.** With these, 107 configurations of this template have
   been tried on 2005 to 2020. No arm may be called a winner on its
   best cell; what is carried is the mean over starts and seeds. 2021 to
   2026 still chooses nothing.

### 91. Contributions stay available; a log file per day; a second model that sells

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

### 92. Step 0 read: which portfolios pass, what is carried, and two corrections

*What happened (2026-12-01).* The 77 runs of decision 90 completed, 107
of 107 in all. Tables: [the note](2026-12-01-reference-portfolios.md).

*Corrections to decision 90.* (1) It said C at N = 10, line 600 earned
five points more than any other C arm. The next arm then was N = 50,
line 500: the gap is 3.7 points (16.97% against 13.25%). (2) It said all
1,342 buys of the old v1.5.1 run to 2020 were in the new book on the
same dates. Only the 148 dates on which the new run traded were
compared, of the old run's 192 buy dates; the others are unchecked. The
replay of the final value to the cent stands.

*The predictions of 89.6.* (a), (b), (c), (g), (h) held. (d) half: C
rose to 3N, but turnover at N = 10 fell from 277% to 180%, not by half,
and the gain did not end at 10N. (e) half: shallower drawdowns at the
exact line, and the lead grew with N. (f) missed narrowly (E1 +1.2).

*The predictions of 90.4.* (a) held for E10 and E11 (0.04 to 0.61);
missed for two of three C arms at N = 10, whose seeds differ by less
than predicted (1.06, 0.78, 0.62). (b) held: C at N = 10, line 600
ranges over 6.35 points by start month and its mean excess is +4.0, not
+7.6. (c) held: C at N = 50, line 500 ranges over 0.77 and leads SPY at
every start by 3.5 or more; the rival failed. (d) held: the limit is
+1.4 against +3.8 at N = 50, and +4.2 against +0.7 at N = 10 on 16
stocks. (e) held: +1.13 to +1.20.

*Measured.* Against SPY over 2005 to 2020 at three seeds: C at the exact
line is behind at N = 10 (-2.6 points a year) and 20 (-1.3), level at 30
and ahead at 50 (+1.5). At line 10N it is +1.0, +3.0, +2.7 and +4.0. The
means over start months at 10N are +0.1, +1.9, +2.5 and +4.0. E10 at
line 200 is +2.4 (seeds) and +2.0 (starts), with the shallowest drawdown
(-33%, -40% from the 2006 start). **From 2021 every model arm trails
SPY**: by 7.0 points a year for C at N = 50, line 500 and by 0.8 for E11
at N = 25, line 50; E1, with no model, by 0.4.

*Hypotheses, not shown.* The ranking pays at its training horizon, so
selling on a fresh list gives the gain up and pays costs to do it. A
larger N removes the luck of the starting list. The limit being worse
than line 500 at N = 50 says that the sale adds something there; it is
one seed and one start.

*Decided:*

1. **The return and drawdown clauses of the portfolio rule** are passed
   at all three seeds by C at 10N for all four N, at line 600 (N = 10)
   and at N = 50 exact; by E10 at both lines; and by E11 at all four
   settings. C at the exact line fails at N = 10 and 20 and at N = 30
   (one seed of three ahead). The screen clause is taken from the
   control's record (89.4) and was not re-measured for E10 and E11.
   C at N = 10, line 100 is then behind SPY at three of five starts and
   is not carried.
2. **Carried as the reference: C at N = 50, line 500.** Of the
   arms run at three seeds and five starts whose start range is under
   one point it has the largest mean; it is ahead in both halves at
   every seed and has no dominant stock. (Halves were not computed for
   every arm.) It was
   chosen from 107 configurations on the years it is judged on, so its
   +4.0 is selection-biased. E10 at line 200 is carried beside it as the
   lower-drawdown arm, and E1 as the no-model bar. Line 600 at N = 20,
   30 and 50 is as good or better at one seed and one start (+5.2, +4.8,
   +4.3); it was run as a limit test and is not carried.
3. **C at N = 10, line 600 is not carried**: the start month alone moves
   it by 6.35 points.
4. **The paper portfolios are put to Carter, not changed.** A and C hold
   the exact top ten, the arm that trails SPY by 2.6 points a year on
   2005 to 2020.

*Reproduced with the code of decision 91, on real data:*
`bt_nonloser_mom_roc_top10_cap2_rankfloor_v151` (deposits,
`buy_and_hold`, 1,812 trades; every equity column identical) and
`bt89_c_n10_l10` (1,862 trades; identical, the index to 1e-14). Written
to a scratch store, so no ledger row was added. *Not done:* no holdout
look, no deployment.
