# Decisions in force

This file lists every decision that still affects future work: the
rules, criteria, settings and working assumptions that a session must
respect, the one-time actions that have been decided but not yet done,
the questions waiting on Carter, and the lines of research that are
closed. Each entry says what is in force, why, and which numbered
decisions hold the full reasoning.

The numbered decisions themselves are in their original decision log:

- [notes/2026-09-29-decisions.md](notes/2026-09-29-decisions.md),
  decisions 1 to 72 (closed; never edited again);
- [notes/2026-11-26-decisions.md](notes/2026-11-26-decisions.md),
  decisions 73 to 86 (closed);
- [notes/2026-12-01-decisions.md](notes/2026-12-01-decisions.md),
  decisions 87 onward. Each day's decisions go in a file of that day's
  date (91.3).

A link such as "(85.1)" means decision 85, item 1. How this file is
kept current is in [agents.md](agents.md), "The records". In short: a
new standing decision gets a line here in the same commit that logs it;
a changed decision has its line rewritten; a one-time action is removed
once done; a closed line of research gets one line at the end.

## The goal

- **The thesis.** A model with high precision on a modest return
  target beats the market over the long run by avoiding big losers.
  Precision of 0.65 is a reference point, not a minimum. (Preamble of
  the first log; [GLOSSARY](../GLOSSARY.md), "The thesis".)
- **The goal of record.** In principle, more money than SPY over the
  long run. For now a portfolio is judged on return per unit of risk,
  by the rule under "How a portfolio is judged". The stretch target is
  20% a year, and deep-value stocks are the direction to keep working.
  Carter's reasons: the present period looks like one in which value
  strategies trail and should recover, and a simulated final value
  depends heavily on fees and taxes. (83.1, 85.1;
  [why not the market](notes/2026-11-27-why-not-the-market.md).)
- **Money comes before the form of the thesis.** If more money needs a
  different approach from loser-avoidance, the approach changes, as
  long as the method stays principled. (43.2, 47.)
- **A manageable list.** The number of picks must suit one person
  working a few hours a week: few dozen a quarter is fine, a thousand is
  not. (Preamble of the first log.)

## How a portfolio is judged

- **The portfolio rule.** A portfolio is carried to three seeds, and
  then proposed to Carter, when over the walk-forward years 2005 to
  2020 it beats SPY on CAGR and on worst drawdown, and its buys pass the
  screen rule below against the control. Its return and drawdown in 2021
  to 2026 are reported beside the rule as context. Doing well in both
  periods remains the ideal and is said when it happens. Under the
  present template the return and drawdown clauses are passed at three
  seeds by the candidate at selling line 10N, E10 and E11, and not by
  the candidate at the exact line for N = 10, 20 and 30. (85.1, amending
  83.1; 87.3, 92.1.)
- **The reference portfolio is the candidate at N = 50 with the selling
  line at 500**, sector cap 10 of 50. E10 at line 200 and E1 (no model)
  stand beside it. It was chosen from 107 configurations on the years
  it is judged on. A single start month is not evidence for a portfolio
  of ten held for years. (89, 92.2, 92.3.)
- **Why 2021 to 2026 does not judge, and the caveat.** The ground is the
  working assumption that those years are a bubble. It is an assumption,
  open to challenge, and every portfolio is measured on both periods for
  that reason. (70.1, 85.1, 88.4.)
- **The backtest template.** One starting sum in both legs and no later
  contribution (`monthly_cash = 0`, the default). The portfolio holds the month's top N (`hold_top_k`): a
  holding is sold only when it leaves the list, the cash buys the new
  picks towards their target weights, and what stays is neither sold nor
  trimmed. 35 basis points a side, inside Carter's liquidity floor
  `dollar_volume_3m_rank >= 0.2`, buys and valuation to 2026-08-21. No
  price floor: the volume floor is enough (88.3). Every backtest is a
  trial and is counted. The template is not tuned to each candidate, and
  the per-year table is read, not the final figure alone. (6, 25.2, 28,
  87.1, 87.2.)
- **The metric of record for a backtest is the CAGR**, the annual growth
  of the starting sum into the final value. With no contributions it is
  also the time-weighted return, so one return is reported. Taxes and a
  cost model by size and era are not in the engine yet and are named in
  each report's caveats. (72, 73.3, 84.4, 87.1.)
- **Old and new backtests are not compared.** A report written before
  decision 87 had monthly deposits, a money-weighted `cagr` and a
  portfolio that never sold. (87.4.)
- **Nothing implemented is removed.** Contributions, deposit schedules
  and `buy_and_hold` stay in the engine, off by default, and every
  earlier config loads with its hash unchanged. A new strategy is added
  beside the earlier ones. A run with deposits is compared only with
  others of its kind. (91.1, 91.2.)

## How a model or a selection is judged

- **Read every selection against same-size peers.** Company size
  decides more than any model, so a selection is compared with stocks
  of the same size, never only with all rows or with SPY. Backtests
  report `vs_peers`; the screen uses `peer_column =
  "log_marketcap_rank"`. Picks are not asked to foresee crashes; crash
  years are read like any other. (32, 50.)
- **The screen rule.** An arm's picks are compared with same-size peers
  on two outcomes: the lead (the picks' mean three-year CAGR minus their
  peers') and the share of picks that lost money. The comparison is
  paired by test year with the control, which is the candidate's forest
  in cell C on the 112 old rank columns inside the 100k floor (p@20
  0.75, a lead of +0.029 a year, 17% losers against 30% for its peers,
  on `dataset_v1.5.1`). An arm passes when its gain over the control is
  positive at about two standard errors, ahead in ten or more of the
  sixteen years, and no worse than noise in either half (2005 to 2012,
  2013 to 2020), on both outcomes. A passing arm goes to three seeds,
  then to a backtest. (74.4, building on 16, 33, 34.3, 50.)
- **The control runs inside every sweep.** Cell C, the 112 old ranks,
  seed 23, `universe_scope = "test"`, so that every pairing stays
  within one file. The control at three seeds is the `dataset_v1.5.1`
  reference for cell C inside the floor. (75.3, 78.1.)
- **A screen gain is not a money gain.** An arm goes from the screen
  to seeds and a backtest, never straight into the candidate. This has
  failed three times: the 8-K counts led by 1.1 points a year at three
  seeds and ended with 5% to 9% less money. `vml-backtest` is the
  yardstick of record. (47, 51, 77.)
- **Precision ranks a model only on its own label.** p@20 and PR-AUC
  say how well an arm predicts its label. They do not say what a
  portfolio of its picks does: LightGBM matches the forest's p@20 and
  its picks have no lead over their peers. (74.4, 76, 78.1.)
- **Three seeds before anything is carried forward.** A result that
  fails on seeds 232 or 1776 is not carried. (9, 36, 74.4.)
- **A bar set before a run is a prediction, not a gate.** It is
  written down and graded; a miss is read, not used to discard an arm
  that is better than noise. (50.)
- **2021 to 2026 is not used to evaluate** a model. A new model is
  judged on the walk-forward years 2005 to 2020, and 2021 to 2026 is
  reported beside it as context, neither a veto nor a selection
  criterion. The reason and its caveat are under "How a portfolio is
  judged". (85.1, 88.4.)

## Data

- **New work uses `dataset_v1.5.1`.** 
- **A universe applies everywhere a model is used.** A run inside a
  universe is its own ledger cell and is never compared with a run over
  all rows. The universe applies to training, testing, deployment and
  inference alike, and a backtest refuses a bundle trained inside a
  universe unless it filters on the same columns. A holdout look inside
  a universe uses up the whole label's cell. (15, 25.1.)

## The candidate and paper trading

- **The candidate** is a forest trained on cell C, the label "not a
  loser" (`fwd_3y_cagr >= 0 & fwd_3y_max_drawdown_from_entry < 0.3`),
  combined by mean rank with 12-month momentum and return on capital.
  The portfolio buys the ten highest-ranked stocks each month, at most
  two per sector, with equal weights, inside the floor
  `dollar_volume_3m_rank >= 0.2`. All three legs were refit on
  `dataset_v1.4.1`. (24, 25.2, 55, 77.2.)
- **The sector cap stays** as a safeguard, though it rarely binds now
  that return on capital is in the blend. (7, 25.3.)
- **The larger-half filter is rejected.** `log_marketcap_rank >= 0.5`
  earns more only because a few very large companies carry this market.
  The candidate does not change. (58, 88.1.)
- **Paper trading.** The fixed candidate is paper-traded in three
  portfolios, each from one starting sum. A holds the month's ten picks
  and sells one when it leaves the list. B sells a holding once it is
  outside the top 20% of the month's ranking (the rank sell discipline).
  C is A with the forest trained before 2021-01-01; A and C run side by
  side until one is clearly better or it is confirmed that the cutoff
  makes no difference. Paper trading uses the models that inference
  uses. The runbook is [paper-trading.md](paper-trading.md). (21, 24,
  36, 60, 88.2, 88.5.)
- **Historical analogues are not estimates.** Their outcomes are
  in-sample for the deployment forest, and nothing `vml-analogues`
  produces may become a model input. (37.)

## Direction

- **The working assumption** is that 2021 to 2026 is a bubble led by
  stocks that fail a value investor's test. A value strategy trails
  through such a period, leads again during and after the correction,
  and should be waited out. It is an assumption, not a conclusion.
  (36, 83.4.)
- **The three remedies lead the plan**, in the order of the evidence
  behind them (81, 85.2):
  1. Put the model's loser-avoidance inside the index's cap-weighted
     structure. E11 is the first instance.
  2. Give the portfolio a reason to buy less when the market is dear:
     the market-state columns from upstream, or a valuation floor on
     each row tight enough to make the portfolio hold cash.
  3. Raise the picks' upside without raising their losers.
- **The region search is open again.** A model is trained inside a
  region of the universe to see whether it separates the big winners
  there better than the same model does across the universe. Each
  region is tried two ways: as a `[[universe]]` (its own cell, read
  against in-region peers) and with `[emphasis]` (every row kept, the
  region's training weight multiplied, one file per factor). The picks
  are read on the control's outcomes: the lead over same-size peers,
  the share that lost money and the share that doubled, inside the
  region and against the control's picks. The regions and the
  predictions are written in a decision before any run. Carter's first
  region is stocks 30% or more below their one-year high
  (`dist_52w_high <= -0.3`). (85.3.)
- **Confidence and partial cash, later.** With a well-calibrated model
  the portfolio would buy only above a confidence (say 0.75) and cap any
  stock at a share of the portfolio (say 5%), holding the rest in cash
  for later picks. Until such a model exists, each month's top N is
  equal-weighted. The score floor exists and the cap is in TODO.md.
  Selection by calibrated confidence is a closed line of research
  (findings.md), so this waits on a new model. (87.6.)
- **Deep value.** Graham's measures (`ncav_to_marketcap`, tangible book
  value against market capitalization, the earnings yield) are tried as
  floors and as universes, with the forest's loser-avoidance as the
  gate and the five-year horizon as the outcome. Each experiment gets
  its own decision and predictions first. (83.5.)
- **Downside models are kept, as filters.** A downside model is judged
  by whether dropping its worst-scored stocks lowers another model's
  losers without cutting their lead. (43.1.)

## How sessions work

- **Goal-directed sessions are the standing arrangement.** An agent may
  open new directions and build code on feature branches, provided
  every decision is logged before it is acted on and every run carries
  its prediction. It may promote results and build the results branch.
  A holdout look, a deployment and any merge into `Claude` stay
  Carter's. (27; [agents.md](agents.md).)
- **The records layout.** Decisions are logged in the dated decision
  log and summarized here; findings.md says what is known; next-steps.md
  says what to do next; TODO.md lists code still to build; agents.md is
  the agent's manual and setup.md is Carter's. A decision goes in the
  log file of the day it is made, never in an earlier day's. "Where the
  project stands" in findings.md is always current and has no date.
  (73.2, 86, 91.3.)
- **Lab branches.** Created from `origin/Claude` with `vml-queue
  new-lab`, never from another lab branch, and archived with `vml-queue
  archive-lab --delete` once the session's results branch has merged.
  (68.)
- **One heavy job at a time.** A `dataset_v1.5.1` backtest peaks at
  4.4 to 5.9 GB with its refits cached and 10 GB without (13.8 GB
  before 2026-12-01). It runs with nothing else heavy in memory.
  Unattended chains are allowed: 107 ran. (68, 77.4, 89.)

## Open actions

One-time actions that are decided and not yet done. Each is removed
when done. The order of work and the first concrete step of each are
in [next-steps.md](next-steps.md).

- Produce E11's pick list beside the candidate's, if Carter still wants
  it after decision 92. (83.3.)
- Write the decision for a valuation floor tight enough to hold cash,
  with predictions, then run it. (85.2.)
- Write the decision for the region search, with the regions and the
  predictions, then run it. (85.3.)
- Write the decisions for the deep-value experiments. (83.5.)
- Finish the backtest realism audit: a cost model by size and era,
  taxes, market impact. None blocks current work. (83.2; TODO.md.)

## Waiting on Carter

- **Which line and N the paper portfolios follow** (92.4). Carter
  approved a wider selling line and the 2021-01-01 cutoff (89). Paper
  portfolios A and C still follow the exact top ten, which trails SPY by
  2.6 points a year on 2005 to 2020. The proposal is the reference,
  N = 50 and line 500, for both, starting with the next list.
- **The F50 portfolio** (71.1). Whether the portfolio of fallen stocks
  runs beside the candidate. It beat SPY before 2021 at three seeds by
  0.3 to 0.6 points of CAGR, with a drawdown of −58%, and is far behind
  the candidate.
- **Forward the upstream requests**: the Foamex price check (73.1), the
  market-state columns (46, 80.7) and the others listed in TODO.md,
  "Upstream requests".
- **Two rules for other model families** (36; research plan item 7):
  fold-internal median imputation with an is-missing indicator, for
  models that cannot take NULLs; and whether a learned transform
  (clusters, embeddings) is allowed when it is fitted on the fold's
  training rows and saved in the fold's bundle. Also whether PyTorch
  may join the dependencies.

