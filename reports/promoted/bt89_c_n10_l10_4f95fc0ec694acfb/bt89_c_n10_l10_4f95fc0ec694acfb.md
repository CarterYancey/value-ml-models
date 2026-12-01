# Portfolio backtest — bt89_c_n10_l10

- run `3a6dedb53ff4`, git `d730489ca77ced32fe1c9f823c6f5409a3323bb0`, backtest config `4f95fc0ec694acfb`
- dataset `1.5.1` (sha256 `225174868902e363fa8e78a42edfd661fb67fdaaac0fa5b03d073524d2776682`), price panel `prices_v1.0` (benchmark `SPY`)
- buy window: 2005–2026 (last buy 2026-08-21), valuation through 2026-08-21; trade years past a bundle's walk-forward folds are served by `model_update = "refit"` (see the bundle list below)
- both legs start with 10,000.00 on the first trading day and receive nothing more; the strategy trades on the first trading day of each month, the benchmark is bought once, in fractional shares, and held

**These are simulated, cost-adjusted paper results under the assumptions below — not live performance.** Scores come from walk-forward fold models (each trade year scored by a model trained, purged and embargoed, on years before it); deployment bundles are never backtested.

## Headline

| leg       | initial_cash | final_value | cagr   | max_drawdown | costs_paid |
| --------- | ------------ | ----------- | ------ | ------------ | ---------- |
| strategy  | 10,000.00    | 34,345.96   | 5.87%  | -54.90%      | 7,073.34   |
| benchmark | 10,000.00    | 94,388.84   | 10.94% | -52.91%      | 0.00       |

`cagr` is the annual growth of the starting sum into the final value, the metric of record. Not comparable with reports written before decision 87, whose legs received monthly deposits and whose `cagr` was money-weighted.

## By period

| period                | cagr  | benchmark_cagr | drawdown | benchmark_drawdown |
| --------------------- | ----- | -------------- | -------- | ------------------ |
| whole run             | 5.87% | 10.94%         | -54.90%  | -52.91%            |
| through 2020 (judged) | 6.33% | 9.41%          | -54.90%  | -52.91%            |
| from 2021 (context)   | 4.59% | 15.38%         | -20.86%  | -22.37%            |

One continuous run, split at the first valuation of 2021. A portfolio is judged on the years through 2020; the later years are context (decision 85.1).

## Per-year results (era slice)

| year              | strategy | benchmark | excess  | n_buys | mean_pick_score |
| ----------------- | -------- | --------- | ------- | ------ | --------------- |
| 2005              | -2.81%   | 7.18%     | -9.99%  | 28     | -376.3571       |
| 2006              | -3.58%   | 13.64%    | -17.22% | 26     | -390.1538       |
| 2007              | -5.75%   | 4.40%     | -10.15% | 28     | -364.0833       |
| 2008 (GFC)        | -32.89%  | -34.33%   | 1.44%   | 31     | -304.1290       |
| 2009 (GFC)        | 12.51%   | 24.75%    | -12.23% | 31     | -216.7419       |
| 2010              | 25.06%   | 14.31%    | 10.75%  | 29     | -384.8046       |
| 2011              | 8.62%    | 2.45%     | 6.17%   | 30     | -299.2778       |
| 2012              | 14.75%   | 17.10%    | -2.35%  | 28     | -202.3214       |
| 2013              | 21.49%   | 27.76%    | -6.28%  | 28     | -269.4405       |
| 2014              | 14.09%   | 14.50%    | -0.41%  | 25     | -305.8800       |
| 2015              | 6.77%    | -0.11%    | 6.88%   | 22     | -216.1667       |
| 2016              | 5.82%    | 14.46%    | -8.64%  | 31     | -186.7097       |
| 2017              | 26.44%   | 21.64%    | 4.80%   | 27     | -287.9383       |
| 2018              | -2.92%   | -5.14%    | 2.22%   | 27     | -258.3086       |
| 2019              | 19.58%   | 32.31%    | -12.73% | 33     | -218.1010       |
| 2020 (COVID)      | 11.68%   | 15.68%    | -4.00%  | 30     | -216.4222       |
| 2021              | 7.89%    | 31.28%    | -23.38% | 31     | -361.0753       |
| 2022 (rate-shock) | -16.66%  | -18.99%   | 2.32%   | 29     | -243.0230       |
| 2023              | 7.41%    | 26.01%    | -18.60% | 30     | -230.0222       |
| 2024              | 10.94%   | 25.28%    | -14.34% | 27     | -265.8272       |
| 2025              | 7.67%    | 18.22%    | -10.55% | 23     | -246.7681       |
| 2026              | 11.55%   | 12.68%    | -1.13%  | 18     | -291.1111       |

**Defensive hypothesis:** Benchmark down-years in window: 4; strategy lost less (positive excess) in 4 of them. See the tagged rows above — few, correlated observations, wide uncertainty.

## Strategy definition

- signal: 3 walk-forward model(s), combined by `mean_rank`

- filters (NULL fails any screen):
- (none)
- investability filter:
- `dollar_volume_3m_rank >= 0.2`
- selection: top 10 by combined score, `equal`-weighted; strategy `hold_top_k`; at most 2 of a rebalance's buys per `sector`, walked in score order
- a holding is sold once it is no longer among the month's top 10; one that still is, is never sold or trimmed, so weights drift. Cash buys the new picks towards their target weights first, then tops up holdings below theirs
- costs: 35.0 bps per side (benchmark 0.0 bps)

## What was bought, by `sector`

Shares of the number of buys. A portfolio whose buys sit in one group is one bet, however many stocks it holds.

| group                  | buys | share  |
| ---------------------- | ---- | ------ |
| Industrials            | 104  | 16.99% |
| Technology             | 104  | 16.99% |
| Healthcare             | 99   | 16.18% |
| Consumer Cyclical      | 93   | 15.20% |
| Consumer Defensive     | 89   | 14.54% |
| Communication Services | 39   | 6.37%  |
| Basic Materials        | 30   | 4.90%  |
| Financial Services     | 27   | 4.41%  |
| Energy                 | 17   | 2.78%  |
| Real Estate            | 7    | 1.14%  |
| Utilities              | 3    | 0.49%  |

| year | buys | stocks | groups | largest_group      | largest_share |
| ---- | ---- | ------ | ------ | ------------------ | ------------- |
| 2005 | 28   | 26     | 10     | Industrials        | 17.86%        |
| 2006 | 26   | 25     | 9      | Healthcare         | 19.23%        |
| 2007 | 28   | 28     | 9      | Consumer Cyclical  | 21.43%        |
| 2008 | 31   | 29     | 8      | Industrials        | 22.58%        |
| 2009 | 31   | 30     | 10     | Consumer Defensive | 19.35%        |
| 2010 | 29   | 27     | 8      | Consumer Cyclical  | 20.69%        |
| 2011 | 30   | 28     | 9      | Consumer Defensive | 20.00%        |
| 2012 | 28   | 27     | 9      | Healthcare         | 21.43%        |
| 2013 | 28   | 26     | 7      | Healthcare         | 21.43%        |
| 2014 | 25   | 25     | 7      | Healthcare         | 20.00%        |
| 2015 | 22   | 21     | 8      | Industrials        | 22.73%        |
| 2016 | 31   | 28     | 7      | Technology         | 22.58%        |
| 2017 | 27   | 25     | 8      | Consumer Cyclical  | 25.93%        |
| 2018 | 27   | 24     | 8      | Financial Services | 18.52%        |
| 2019 | 33   | 28     | 7      | Consumer Defensive | 21.21%        |
| 2020 | 30   | 30     | 8      | Industrials        | 20.00%        |
| 2021 | 31   | 31     | 8      | Healthcare         | 22.58%        |
| 2022 | 29   | 28     | 9      | Healthcare         | 20.69%        |
| 2023 | 30   | 27     | 8      | Industrials        | 23.33%        |
| 2024 | 27   | 25     | 7      | Industrials        | 25.93%        |
| 2025 | 23   | 22     | 7      | Technology         | 21.74%        |
| 2026 | 18   | 18     | 7      | Technology         | 27.78%        |

## What the buys went on to do

Every buy read on its own, over the 1, 3 years after its trade date, from the price panel: `mean_excess` and `median_excess` are the buys' annualized return minus the benchmark's over the same dates, `beat` the share above it, `lost` the share with a negative return, `early_exit` the share that stopped printing before the horizon (they exit at the final print and the proceeds ride the benchmark to the horizon, as a portfolio reinvests what an acquisition pays out). `n` counts the buys whose horizon ends inside the valuation window. One buy that opened a position, one vote, no costs, and read to the horizon whether or not the portfolio held it that long: this reads the selection, where the headline reads the portfolio.

| year     | buys | n_1y | mean_excess_1y | median_excess_1y | beat_1y | lost_1y | early_exit_1y | n_3y | mean_excess_3y | median_excess_3y | beat_3y | lost_3y | early_exit_3y |
| -------- | ---- | ---- | -------------- | ---------------- | ------- | ------- | ------------- | ---- | -------------- | ---------------- | ------- | ------- | ------------- |
| 2005     | 28   | 28   | -9.24%         | -5.33%           | 32.14%  | 39.29%  | 3.57%         | 28   | -5.98%         | -0.60%           | 50.00%  | 32.14%  | 21.43%        |
| 2006     | 26   | 26   | -12.50%        | -14.66%          | 19.23%  | 50.00%  | 7.69%         | 26   | -2.22%         | 1.15%            | 53.85%  | 84.62%  | 7.69%         |
| 2007     | 28   | 28   | 2.57%          | 1.79%            | 50.00%  | 71.43%  | 3.57%         | 28   | 7.26%          | 7.64%            | 75.00%  | 53.57%  | 10.71%        |
| 2008     | 31   | 31   | 10.77%         | 13.92%           | 70.97%  | 83.87%  | 3.23%         | 31   | 6.86%          | 7.59%            | 83.87%  | 19.35%  | 6.45%         |
| 2009     | 31   | 31   | 4.48%          | 0.19%            | 54.84%  | 19.35%  | 9.68%         | 31   | -2.18%         | -2.16%           | 48.39%  | 9.68%   | 19.35%        |
| 2010     | 29   | 29   | 24.62%         | 15.96%           | 72.41%  | 10.34%  | 3.45%         | 29   | 6.29%          | 7.33%            | 72.41%  | 3.45%   | 10.34%        |
| 2011     | 30   | 30   | 6.45%          | 2.71%            | 60.00%  | 23.33%  | 6.67%         | 30   | 4.02%          | 4.93%            | 63.33%  | 10.00%  | 10.00%        |
| 2012     | 28   | 28   | 2.92%          | -3.05%           | 42.86%  | 10.71%  | 0.00%         | 28   | -2.60%         | 2.01%            | 50.00%  | 17.86%  | 0.00%         |
| 2013     | 28   | 28   | -1.92%         | -3.43%           | 39.29%  | 14.29%  | 3.57%         | 28   | -0.15%         | 0.59%            | 50.00%  | 25.00%  | 7.14%         |
| 2014     | 25   | 25   | 7.70%          | 11.76%           | 72.00%  | 16.00%  | 0.00%         | 25   | 1.10%          | -0.09%           | 48.00%  | 12.00%  | 8.00%         |
| 2015     | 22   | 22   | 6.41%          | 2.84%            | 59.09%  | 22.73%  | 0.00%         | 22   | 3.12%          | 4.74%            | 68.18%  | 13.64%  | 4.55%         |
| 2016     | 31   | 31   | -2.91%         | -4.05%           | 38.71%  | 19.35%  | 3.23%         | 31   | 2.14%          | 3.94%            | 61.29%  | 16.13%  | 3.23%         |
| 2017     | 27   | 27   | 5.25%          | 3.30%            | 55.56%  | 14.81%  | 0.00%         | 27   | 1.13%          | 1.73%            | 51.85%  | 29.63%  | 14.81%        |
| 2018     | 27   | 27   | 5.47%          | 2.83%            | 66.67%  | 29.63%  | 0.00%         | 27   | 2.92%          | -1.08%           | 44.44%  | 3.70%   | 7.41%         |
| 2019     | 33   | 33   | -3.33%         | -2.25%           | 45.45%  | 33.33%  | 0.00%         | 33   | -6.54%         | -7.43%           | 18.18%  | 12.12%  | 0.00%         |
| 2020     | 30   | 30   | -10.61%        | -2.88%           | 46.67%  | 16.67%  | 0.00%         | 30   | -3.08%         | -2.04%           | 40.00%  | 20.00%  | 6.67%         |
| 2021     | 31   | 31   | -20.53%        | -19.50%          | 19.35%  | 67.74%  | 0.00%         | 31   | -18.71%        | -10.17%          | 9.68%   | 48.39%  | 0.00%         |
| 2022     | 29   | 29   | 1.52%          | -2.75%           | 48.28%  | 51.72%  | 0.00%         | 29   | -6.09%         | -7.59%           | 34.48%  | 24.14%  | 6.90%         |
| 2023     | 30   | 30   | -5.00%         | -11.71%          | 23.33%  | 33.33%  | 0.00%         | 23   | -14.29%        | -18.11%          | 13.04%  | 26.09%  | 0.00%         |
| 2024     | 27   | 27   | -2.75%         | -5.12%           | 37.04%  | 22.22%  | 0.00%         | 0    | —              | —                | —       | —       | —             |
| 2025     | 23   | 18   | -13.47%        | -18.16%          | 27.78%  | 44.44%  | 0.00%         | 0    | —              | —                | —       | —       | —             |
| 2026     | 18   | 0    | —              | —                | —       | —       | —             | 0    | —              | —                | —       | —       | —             |
| all buys | 612  | 589  | -0.10%         | -1.39%           | 46.86%  | 33.28%  | 2.21%         | 537  | -1.44%         | -0.26%           | 49.16%  | 24.02%  | 7.64%         |

### Against the stocks they were chosen from

The same reading for every candidate of every rebalance (each stock that passed the screens and had a quote), equal-weighted: `candidates_excess` is their mean annualized return minus the benchmark's, `vs_candidates` the buys' mean minus theirs, `*_lost` the shares with a negative return. `peers_excess` is the mean, over the buys, of the candidates of the same rebalance in the same band of `log_marketcap_rank` (20 bands), and `vs_peers` the buys' mean lead over them. **Read `vs_peers` for the selection.** Against a capitalization-weighted benchmark the average small stock trails by a wide margin in every period, so a ranking that only prefers large companies beats `candidates` without choosing well among them; and when `candidates_excess` and `peers_excess` are far below zero, the benchmark outran equal-weighted stocks of every kind and no equal-weighted selection from this universe kept up with it.

Over 3 years:

| year     | buys | buys_excess | candidates_excess | vs_candidates | peers_excess | vs_peers | buys_lost | candidates_lost | peers_lost |
| -------- | ---- | ----------- | ----------------- | ------------- | ------------ | -------- | --------- | --------------- | ---------- |
| 2005     | 28   | -5.98%      | -7.65%            | 1.68%         | -3.31%       | -2.67%   | 32.14%    | 51.93%          | 42.96%     |
| 2006     | 26   | -2.22%      | -9.20%            | 6.98%         | -2.50%       | 0.27%    | 84.62%    | 77.47%          | 73.92%     |
| 2007     | 28   | 7.26%       | -6.61%            | 13.87%        | 0.20%        | 7.07%    | 53.57%    | 69.62%          | 66.49%     |
| 2008     | 31   | 6.86%       | -1.41%            | 8.26%         | 1.46%        | 5.40%    | 19.35%    | 42.57%          | 38.70%     |
| 2009     | 31   | -2.18%      | -0.01%            | -2.17%        | 1.99%        | -4.17%   | 9.68%     | 24.96%          | 15.46%     |
| 2010     | 29   | 6.29%       | -5.91%            | 12.20%        | -0.87%       | 7.15%    | 3.45%     | 27.42%          | 16.79%     |
| 2011     | 30   | 4.02%       | -7.68%            | 11.70%        | -3.17%       | 7.19%    | 10.00%    | 27.47%          | 15.73%     |
| 2012     | 28   | -2.60%      | -7.07%            | 4.47%         | -3.11%       | 0.51%    | 17.86%    | 27.79%          | 19.58%     |
| 2013     | 28   | -0.15%      | -10.38%           | 10.23%        | -4.77%       | 4.62%    | 25.00%    | 39.52%          | 27.18%     |
| 2014     | 25   | 1.10%       | -11.40%           | 12.50%        | -4.61%       | 5.71%    | 12.00%    | 41.08%          | 29.51%     |
| 2015     | 22   | 3.12%       | -10.39%           | 13.50%        | -4.78%       | 7.89%    | 13.64%    | 37.61%          | 26.65%     |
| 2016     | 31   | 2.14%       | -9.18%            | 11.32%        | -3.93%       | 6.07%    | 16.13%    | 35.01%          | 24.37%     |
| 2017     | 27   | 1.13%       | -14.54%           | 15.67%        | -8.10%       | 9.23%    | 29.63%    | 50.60%          | 42.21%     |
| 2018     | 27   | 2.92%       | -11.65%           | 14.56%        | -4.85%       | 7.77%    | 3.70%     | 36.68%          | 22.35%     |
| 2019     | 33   | -6.54%      | -11.93%           | 5.39%         | -5.00%       | -1.53%   | 12.12%    | 39.82%          | 23.75%     |
| 2020     | 30   | -3.08%      | -8.77%            | 5.69%         | -2.35%       | -0.73%   | 20.00%    | 39.44%          | 24.53%     |
| 2021     | 31   | -18.71%     | -21.47%           | 2.76%         | -12.20%      | -6.52%   | 48.39%    | 56.31%          | 46.06%     |
| 2022     | 29   | -6.09%      | -22.27%           | 16.18%        | -9.05%       | 2.96%    | 24.14%    | 52.54%          | 36.48%     |
| 2023     | 23   | -14.29%     | -21.29%           | 7.00%         | -10.57%      | -3.72%   | 26.09%    | 46.03%          | 29.19%     |
| all buys | 537  | -1.44%      | -10.29%           | 8.85%         | -4.09%       | 2.65%    | 24.02%    | 44.04%          | 32.46%     |

Over 1 year:

| year     | buys | buys_excess | candidates_excess | vs_candidates | peers_excess | vs_peers | buys_lost | candidates_lost | peers_lost |
| -------- | ---- | ----------- | ----------------- | ------------- | ------------ | -------- | --------- | --------------- | ---------- |
| 2005     | 28   | -9.24%      | 5.25%             | -14.49%       | 4.35%        | -13.59%  | 39.29%    | 38.73%          | 35.69%     |
| 2006     | 26   | -12.50%     | -0.15%            | -12.34%       | 1.93%        | -14.43%  | 50.00%    | 38.08%          | 24.86%     |
| 2007     | 28   | 2.57%       | -7.00%            | 9.57%         | 2.57%        | -0.00%   | 71.43%    | 73.36%          | 66.91%     |
| 2008     | 31   | 10.77%      | 4.28%             | 6.49%         | 0.75%        | 10.02%   | 83.87%    | 73.80%          | 80.49%     |
| 2009     | 31   | 4.48%       | 31.66%            | -27.18%       | 14.81%       | -10.33%  | 19.35%    | 23.03%          | 16.38%     |
| 2010     | 29   | 24.62%      | 5.09%             | 19.53%        | 8.04%        | 16.59%   | 10.34%    | 33.28%          | 24.24%     |
| 2011     | 30   | 6.45%       | -7.55%            | 13.99%        | -4.22%       | 10.67%   | 23.33%    | 48.29%          | 38.30%     |
| 2012     | 28   | 2.92%       | 3.72%             | -0.79%        | 2.72%        | 0.21%    | 10.71%    | 27.49%          | 21.86%     |
| 2013     | 28   | -1.92%      | 1.72%             | -3.64%        | 1.02%        | -2.95%   | 14.29%    | 28.73%          | 18.07%     |
| 2014     | 25   | 7.70%       | -7.02%            | 14.72%        | -2.45%       | 10.16%   | 16.00%    | 47.37%          | 37.32%     |
| 2015     | 22   | 6.41%       | -9.45%            | 15.86%        | -3.51%       | 9.93%    | 22.73%    | 56.17%          | 46.06%     |
| 2016     | 31   | -2.91%      | 2.15%             | -5.05%        | -1.60%       | -1.31%   | 19.35%    | 30.43%          | 24.45%     |
| 2017     | 27   | 5.25%       | -1.39%            | 6.64%         | -1.71%       | 6.96%    | 14.81%    | 40.54%          | 31.63%     |
| 2018     | 27   | 5.47%       | -9.90%            | 15.38%        | -2.10%       | 7.58%    | 29.63%    | 53.76%          | 44.81%     |
| 2019     | 33   | -3.33%      | -9.73%            | 6.40%         | -4.91%       | 1.58%    | 33.33%    | 55.97%          | 47.17%     |
| 2020     | 30   | -10.61%     | 33.15%            | -43.76%       | 9.88%        | -20.49%  | 16.67%    | 22.31%          | 13.29%     |
| 2021     | 31   | -20.53%     | -16.35%           | -4.18%        | -9.67%       | -10.86%  | 67.74%    | 66.45%          | 60.22%     |
| 2022     | 29   | 1.52%       | -11.56%           | 13.08%        | -1.82%       | 3.35%    | 51.72%    | 58.37%          | 50.13%     |
| 2023     | 30   | -5.00%      | -17.92%           | 12.92%        | -9.58%       | 4.58%    | 33.33%    | 46.09%          | 29.98%     |
| 2024     | 27   | -2.75%      | -10.68%           | 7.93%         | -6.06%       | 3.31%    | 22.22%    | 53.22%          | 40.34%     |
| 2025     | 18   | -13.47%     | 10.29%            | -23.76%       | 0.20%        | -13.67%  | 44.44%    | 40.92%          | 36.93%     |
| all buys | 589  | -0.10%      | -0.84%            | 0.74%         | -0.03%       | -0.07%   | 33.28%    | 46.04%          | 37.67%     |

## Coverage & diagnostics

- rebalance months: 260; months with **no** qualifying candidate: 0; with fewer than top_k=10 candidates: 0; with no purchase: 58
- mean stocks in the point-in-time cross-section: 4063.3 (min 3639)
- mean after the per-model min_score floor: 4063.3 (min 3639)
- mean after the column filters: 4063.3 (min 3639)
- mean after the investability filter: 3244.4 (min 2912)
- mean with a tradable quote: 3164.5 (min 2860)
- holdings sold because they fell below the selling line (10): 600
- turnover: 277% of the portfolio sold a year, mean over the run; cash held: 0.0% of the portfolio, mean over the valuation dates
- forced delisting liquidations: 2 (final-print convention, sell cost applied)

## Assumptions (all of them)

- Execution at the trade date's total-return adjusted close (dividends implicitly reinvested), fractional shares, no market impact beyond the flat per-side cost.
- No taxes on dividends, sales or delistings, for either leg: a book held to the horizon and the benchmark are taxed alike in practice, a selling rule is not (decision 84).
- The benchmark is the bare index: no expense ratio is charged, which flatters it against a fund by roughly its expense ratio compounded over the window.
- Candidates need a print within 3 day(s) of the trade date; positions silent for 30+ days are liquidated at their final print (the upstream delisting convention).
- Signals use each stock's latest completed-quarter median-kind snapshot, at most 200 days old — up to a quarter-plus staler than a live inference run, and ranked within the snapshot's own quarter rather than the trade date's cross-section.
- Trade years inside a bundle's walk-forward folds use that year's fold model (trained purged/embargoed on years before it). Years past the last fold are served by **simulated year-end deployment refits**: the same config refit on every row whose label window was fully observable by Jan 1 of the trade year (+45d settlement lag) — data/manual.md §4 rule 7 applied point-in-time; no split tags are read and no test set exists (see the refit appendix).
- Those later trade years — and all valuation past the last fold — overlap the sealed holdout era. That is what a live simulation requires, but it makes this segment selection-toxic: results there are context; feeding them back into model or strategy selection erodes the holdout.

## Provenance

- backtest configurations tried against dataset `1.5.1`: 5 (this one included; every run is logged, failures too)
- fold definitions: `data/datasets/dataset_v1.5.1/split_folds.parquet` (frozen upstream; the buy window is the intersection of every bundle's fold years)
- model bundles:
- `forest_nonloser_dd30_3y_v151` — label `fwd_3y_cagr >= 0.0 & fwd_3y_max_drawdown_from_entry < 0.3` (3y), model `random_forest`, config `18622748bbbb3719`, train run `3ae9c4fdd685`, folds 2005–2020; 2021–2026 served by year-end refits (from `experiments/models/forest_nonloser_dd30_3y_v151_3ae9c4fdd685`)
- `factor_mom_12_2_3y_v151` — label `fwd_3y_cagr >= 0.0 & fwd_3y_max_drawdown_from_entry < 0.3` (3y), model `rank_factor`, config `5a558bd472f35c81`, train run `14024723ce51`, folds 2005–2020; 2021–2026 served by year-end refits (from `experiments/models/factor_mom_12_2_3y_v151_14024723ce51`)
- `factor_roc_greenblatt_3y_v151` — label `fwd_3y_cagr >= 0.0 & fwd_3y_max_drawdown_from_entry < 0.3` (3y), model `rank_factor`, config `ef0ded7417428fd3`, train run `05dc2c455efc`, folds 2005–2020; 2021–2026 served by year-end refits (from `experiments/models/factor_roc_greenblatt_3y_v151_05dc2c455efc`)

### Simulated year-end refits

One refit per (bundle, trade year) past that bundle's folds — trained on rows whose labels were observable by Jan 1, all snapshot kinds, delistings included, no split tags read. `source = cache` rows were reused from the refit cache (identical by construction: the cache key pins train config, dataset version, year, and label lag):

| bundle                        | trade_year | n_train_rows | effective_train_size | last_usable_snapshot | source |
| ----------------------------- | ---------- | ------------ | -------------------- | -------------------- | ------ |
| forest_nonloser_dd30_3y_v151  | 2021       | 1105684      | 38493.8000           | 2017-11-17           | fit    |
| forest_nonloser_dd30_3y_v151  | 2022       | 1149454      | 39914.7000           | 2018-11-16           | fit    |
| forest_nonloser_dd30_3y_v151  | 2023       | 1193792      | 41336                | 2019-11-15           | fit    |
| forest_nonloser_dd30_3y_v151  | 2024       | 1238172      | 42767.3000           | 2020-11-17           | fit    |
| forest_nonloser_dd30_3y_v151  | 2025       | 1289260      | 44618.4000           | 2021-11-17           | fit    |
| forest_nonloser_dd30_3y_v151  | 2026       | 1344427      | 46562.4000           | 2022-11-17           | fit    |
| factor_mom_12_2_3y_v151       | 2021       | 1105684      | 38493.8000           | 2017-11-17           | fit    |
| factor_mom_12_2_3y_v151       | 2022       | 1149454      | 39914.7000           | 2018-11-16           | fit    |
| factor_mom_12_2_3y_v151       | 2023       | 1193792      | 41336                | 2019-11-15           | fit    |
| factor_mom_12_2_3y_v151       | 2024       | 1238172      | 42767.3000           | 2020-11-17           | fit    |
| factor_mom_12_2_3y_v151       | 2025       | 1289260      | 44618.4000           | 2021-11-17           | fit    |
| factor_mom_12_2_3y_v151       | 2026       | 1344427      | 46562.4000           | 2022-11-17           | fit    |
| factor_roc_greenblatt_3y_v151 | 2021       | 1105684      | 38493.8000           | 2017-11-17           | fit    |
| factor_roc_greenblatt_3y_v151 | 2022       | 1149454      | 39914.7000           | 2018-11-16           | fit    |
| factor_roc_greenblatt_3y_v151 | 2023       | 1193792      | 41336                | 2019-11-15           | fit    |
| factor_roc_greenblatt_3y_v151 | 2024       | 1238172      | 42767.3000           | 2020-11-17           | fit    |
| factor_roc_greenblatt_3y_v151 | 2025       | 1289260      | 44618.4000           | 2021-11-17           | fit    |
| factor_roc_greenblatt_3y_v151 | 2026       | 1344427      | 46562.4000           | 2022-11-17           | fit    |

### Artifacts

- equity_curve: `reports/backtest/bt89_c_n10_l10_4f95fc0ec694acfb_equity.csv`
- trades: `reports/backtest/bt89_c_n10_l10_4f95fc0ec694acfb_trades.csv`
- rebalances: `reports/backtest/bt89_c_n10_l10_4f95fc0ec694acfb_rebalances.csv`
- equity_plot: `reports/backtest/bt89_c_n10_l10_4f95fc0ec694acfb_equity.png`
