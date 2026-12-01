# Portfolio backtest — bt89_roc_n10_l30

- run `3952c92ea2a5`, git `d730489ca77ced32fe1c9f823c6f5409a3323bb0`, backtest config `f5cdc5be8a8f54d5`
- dataset `1.5.1` (sha256 `225174868902e363fa8e78a42edfd661fb67fdaaac0fa5b03d073524d2776682`), price panel `prices_v1.0` (benchmark `SPY`)
- buy window: 2005–2026 (last buy 2026-08-21), valuation through 2026-08-21; trade years past a bundle's walk-forward folds are served by `model_update = "refit"` (see the bundle list below)
- both legs start with 10,000.00 on the first trading day and receive nothing more; the strategy trades on the first trading day of each month, the benchmark is bought once, in fractional shares, and held

**These are simulated, cost-adjusted paper results under the assumptions below — not live performance.** Scores come from walk-forward fold models (each trade year scored by a model trained, purged and embargoed, on years before it); deployment bundles are never backtested.

## Headline

| leg       | initial_cash | final_value | cagr   | max_drawdown | costs_paid |
| --------- | ------------ | ----------- | ------ | ------------ | ---------- |
| strategy  | 10,000.00    | 42,300.29   | 6.90%  | -54.18%      | 6,102.80   |
| benchmark | 10,000.00    | 94,388.84   | 10.94% | -52.91%      | 0.00       |

`cagr` is the annual growth of the starting sum into the final value, the metric of record. Not comparable with reports written before decision 87, whose legs received monthly deposits and whose `cagr` was money-weighted.

## By period

| period                | cagr  | benchmark_cagr | drawdown | benchmark_drawdown |
| --------------------- | ----- | -------------- | -------- | ------------------ |
| whole run             | 6.90% | 10.94%         | -54.18%  | -52.91%            |
| through 2020 (judged) | 7.85% | 9.41%          | -54.18%  | -52.91%            |
| from 2021 (context)   | 4.23% | 15.38%         | -21.63%  | -22.37%            |

One continuous run, split at the first valuation of 2021. A portfolio is judged on the years through 2020; the later years are context (decision 85.1).

## Per-year results (era slice)

| year              | strategy | benchmark | excess  | n_buys | mean_pick_score |
| ----------------- | -------- | --------- | ------- | ------ | --------------- |
| 2005              | 14.15%   | 7.18%     | 6.98%   | 22     | -6.3636         |
| 2006              | 14.84%   | 13.64%    | 1.20%   | 15     | -5.5333         |
| 2007              | -3.83%   | 4.40%     | -8.23%  | 13     | -5              |
| 2008 (GFC)        | -31.62%  | -34.33%   | 2.70%   | 13     | -4.3077         |
| 2009 (GFC)        | 58.93%   | 24.75%    | 34.19%  | 11     | -3.8182         |
| 2010              | 32.85%   | 14.31%    | 18.54%  | 13     | -4.2308         |
| 2011              | 6.53%    | 2.45%     | 4.08%   | 12     | -4.6667         |
| 2012              | 26.18%   | 17.10%    | 9.08%   | 10     | -6              |
| 2013              | 50.78%   | 27.76%    | 23.01%  | 15     | -4.7333         |
| 2014              | -1.43%   | 14.50%    | -15.93% | 15     | -5.8000         |
| 2015              | -22.65%  | -0.11%    | -22.54% | 12     | -4              |
| 2016              | 15.08%   | 14.46%    | 0.62%   | 12     | -5.0833         |
| 2017              | 11.16%   | 21.64%    | -10.48% | 13     | -8.1538         |
| 2018              | -15.71%  | -5.14%    | -10.57% | 12     | -5.5833         |
| 2019              | 18.45%   | 32.31%    | -13.86% | 18     | -5.1667         |
| 2020 (COVID)      | -6.75%   | 15.68%    | -22.43% | 15     | -9              |
| 2021              | 3.18%    | 31.28%    | -28.10% | 17     | -4.3529         |
| 2022 (rate-shock) | -8.00%   | -18.99%   | 10.98%  | 22     | -19.7273        |
| 2023              | 9.09%    | 26.01%    | -16.92% | 26     | -14.4231        |
| 2024              | 19.19%   | 25.28%    | -6.09%  | 15     | -4.8000         |
| 2025              | 12.94%   | 18.22%    | -5.28%  | 14     | -5.4286         |
| 2026              | -9.41%   | 12.68%    | -22.09% | 14     | -6.0714         |

**Defensive hypothesis:** Benchmark down-years in window: 4; strategy lost less (positive excess) in 2 of them. See the tagged rows above — few, correlated observations, wide uncertainty.

## Strategy definition

- signal: 1 walk-forward model(s), combined by `mean_rank`

- filters (NULL fails any screen):
- (none)
- investability filter:
- `dollar_volume_3m_rank >= 0.2`
- selection: top 10 by combined score, `equal`-weighted; strategy `hold_top_k`; at most 2 of a rebalance's buys per `sector`, walked in score order
- a holding is sold once it is no longer among the month's first 30 candidates (the selling line; 10 places are filled); one that still is, is never sold or trimmed, so weights drift. Cash buys the new picks towards their target weights first, then tops up holdings below theirs
- costs: 35.0 bps per side (benchmark 0.0 bps)

## What was bought, by `sector`

Shares of the number of buys. A portfolio whose buys sit in one group is one bet, however many stocks it holds.

| group                  | buys | share  |
| ---------------------- | ---- | ------ |
| Technology             | 64   | 19.45% |
| Industrials            | 47   | 14.29% |
| Healthcare             | 46   | 13.98% |
| Communication Services | 45   | 13.68% |
| Consumer Cyclical      | 39   | 11.85% |
| Financial Services     | 36   | 10.94% |
| Consumer Defensive     | 22   | 6.69%  |
| Energy                 | 18   | 5.47%  |
| Real Estate            | 6    | 1.82%  |
| Basic Materials        | 5    | 1.52%  |
| Utilities              | 1    | 0.30%  |

| year | buys | stocks | groups | largest_group          | largest_share |
| ---- | ---- | ------ | ------ | ---------------------- | ------------- |
| 2005 | 22   | 22     | 7      | Industrials            | 27.27%        |
| 2006 | 15   | 15     | 7      | Technology             | 26.67%        |
| 2007 | 13   | 13     | 8      | Communication Services | 23.08%        |
| 2008 | 13   | 13     | 7      | Financial Services     | 23.08%        |
| 2009 | 11   | 11     | 5      | Technology             | 45.45%        |
| 2010 | 13   | 12     | 7      | Industrials            | 30.77%        |
| 2011 | 12   | 11     | 6      | Technology             | 25.00%        |
| 2012 | 10   | 10     | 5      | Communication Services | 30.00%        |
| 2013 | 15   | 15     | 9      | Industrials            | 20.00%        |
| 2014 | 15   | 15     | 7      | Communication Services | 33.33%        |
| 2015 | 12   | 12     | 9      | Industrials            | 25.00%        |
| 2016 | 12   | 12     | 6      | Technology             | 41.67%        |
| 2017 | 13   | 12     | 6      | Healthcare             | 30.77%        |
| 2018 | 12   | 12     | 8      | Consumer Cyclical      | 25.00%        |
| 2019 | 18   | 18     | 9      | Communication Services | 22.22%        |
| 2020 | 15   | 15     | 9      | Consumer Cyclical      | 26.67%        |
| 2021 | 17   | 17     | 6      | Technology             | 29.41%        |
| 2022 | 22   | 22     | 8      | Financial Services     | 22.73%        |
| 2023 | 26   | 26     | 8      | Financial Services     | 30.77%        |
| 2024 | 15   | 14     | 6      | Financial Services     | 20.00%        |
| 2025 | 14   | 14     | 8      | Healthcare             | 21.43%        |
| 2026 | 14   | 14     | 7      | Technology             | 28.57%        |

## What the buys went on to do

Every buy read on its own, over the 1, 3 years after its trade date, from the price panel: `mean_excess` and `median_excess` are the buys' annualized return minus the benchmark's over the same dates, `beat` the share above it, `lost` the share with a negative return, `early_exit` the share that stopped printing before the horizon (they exit at the final print and the proceeds ride the benchmark to the horizon, as a portfolio reinvests what an acquisition pays out). `n` counts the buys whose horizon ends inside the valuation window. One buy that opened a position, one vote, no costs, and read to the horizon whether or not the portfolio held it that long: this reads the selection, where the headline reads the portfolio.

| year     | buys | n_1y | mean_excess_1y | median_excess_1y | beat_1y | lost_1y | early_exit_1y | n_3y | mean_excess_3y | median_excess_3y | beat_3y | lost_3y | early_exit_3y |
| -------- | ---- | ---- | -------------- | ---------------- | ------- | ------- | ------------- | ---- | -------------- | ---------------- | ------- | ------- | ------------- |
| 2005     | 22   | 22   | 2.73%          | 9.84%            | 59.09%  | 31.82%  | 0.00%         | 22   | -13.53%        | -9.99%           | 27.27%  | 54.55%  | 4.55%         |
| 2006     | 15   | 15   | -2.35%         | -12.37%          | 33.33%  | 40.00%  | 0.00%         | 15   | -12.81%        | -5.32%           | 33.33%  | 73.33%  | 6.67%         |
| 2007     | 13   | 13   | -16.26%        | -13.62%          | 38.46%  | 92.31%  | 7.69%         | 13   | -5.22%         | 0.21%            | 53.85%  | 84.62%  | 15.38%        |
| 2008     | 13   | 13   | 29.24%         | 8.17%            | 53.85%  | 69.23%  | 7.69%         | 13   | 13.75%         | 5.01%            | 69.23%  | 30.77%  | 15.38%        |
| 2009     | 11   | 11   | 29.27%         | 33.37%           | 81.82%  | 9.09%   | 18.18%        | 11   | 17.10%         | 18.91%           | 90.91%  | 9.09%   | 36.36%        |
| 2010     | 13   | 13   | 9.36%          | 4.49%            | 69.23%  | 15.38%  | 7.69%         | 13   | 1.48%          | 3.82%            | 53.85%  | 7.69%   | 15.38%        |
| 2011     | 12   | 12   | -4.05%         | -4.40%           | 50.00%  | 33.33%  | 8.33%         | 12   | 6.61%          | 8.50%            | 75.00%  | 16.67%  | 8.33%         |
| 2012     | 10   | 10   | -4.00%         | -4.41%           | 50.00%  | 40.00%  | 20.00%        | 10   | -5.52%         | -1.76%           | 50.00%  | 10.00%  | 30.00%        |
| 2013     | 15   | 15   | -2.85%         | -6.28%           | 40.00%  | 20.00%  | 0.00%         | 15   | -12.33%        | -1.53%           | 46.67%  | 40.00%  | 6.67%         |
| 2014     | 15   | 15   | -14.26%        | -7.41%           | 46.67%  | 53.33%  | 0.00%         | 15   | -19.08%        | -6.54%           | 40.00%  | 40.00%  | 13.33%        |
| 2015     | 12   | 12   | -24.46%        | -15.05%          | 25.00%  | 66.67%  | 8.33%         | 12   | -0.63%         | 2.00%            | 58.33%  | 25.00%  | 16.67%        |
| 2016     | 12   | 12   | 10.89%         | 7.80%            | 66.67%  | 16.67%  | 0.00%         | 12   | 7.20%          | 4.65%            | 58.33%  | 25.00%  | 16.67%        |
| 2017     | 13   | 13   | -23.80%        | -20.29%          | 23.08%  | 46.15%  | 7.69%         | 13   | -25.35%        | -30.96%          | 30.77%  | 69.23%  | 7.69%         |
| 2018     | 12   | 12   | 0.23%          | 8.30%            | 58.33%  | 41.67%  | 0.00%         | 12   | -0.88%         | 1.09%            | 50.00%  | 16.67%  | 8.33%         |
| 2019     | 18   | 18   | 3.59%          | -20.38%          | 44.44%  | 50.00%  | 5.56%         | 18   | -8.37%         | -10.39%          | 38.89%  | 38.89%  | 11.11%        |
| 2020     | 15   | 15   | -7.46%         | -14.81%          | 33.33%  | 26.67%  | 0.00%         | 15   | -15.48%        | -4.95%           | 33.33%  | 40.00%  | 6.67%         |
| 2021     | 17   | 17   | -24.55%        | -26.55%          | 23.53%  | 70.59%  | 5.88%         | 17   | -20.29%        | -7.17%           | 35.29%  | 41.18%  | 17.65%        |
| 2022     | 22   | 22   | -2.47%         | -4.77%           | 36.36%  | 31.82%  | 22.73%        | 22   | -15.37%        | -10.13%          | 13.64%  | 27.27%  | 31.82%        |
| 2023     | 26   | 26   | -26.41%        | -19.32%          | 19.23%  | 38.46%  | 23.08%        | 20   | -29.59%        | -13.95%          | 20.00%  | 45.00%  | 40.00%        |
| 2024     | 15   | 15   | -8.57%         | -10.85%          | 26.67%  | 33.33%  | 6.67%         | 0    | —              | —                | —       | —       | —             |
| 2025     | 14   | 9    | 36.82%         | -29.77%          | 33.33%  | 55.56%  | 0.00%         | 0    | —              | —                | —       | —       | —             |
| 2026     | 14   | 0    | —              | —                | —       | —       | —             | 0    | —              | —                | —       | —       | —             |
| all buys | 329  | 310  | -3.81%         | -6.58%           | 41.94%  | 41.61%  | 7.74%         | 280  | -9.06%         | -2.20%           | 42.86%  | 38.21%  | 16.43%        |

### Against the stocks they were chosen from

The same reading for every candidate of every rebalance (each stock that passed the screens and had a quote), equal-weighted: `candidates_excess` is their mean annualized return minus the benchmark's, `vs_candidates` the buys' mean minus theirs, `*_lost` the shares with a negative return. `peers_excess` is the mean, over the buys, of the candidates of the same rebalance in the same band of `log_marketcap_rank` (20 bands), and `vs_peers` the buys' mean lead over them. **Read `vs_peers` for the selection.** Against a capitalization-weighted benchmark the average small stock trails by a wide margin in every period, so a ranking that only prefers large companies beats `candidates` without choosing well among them; and when `candidates_excess` and `peers_excess` are far below zero, the benchmark outran equal-weighted stocks of every kind and no equal-weighted selection from this universe kept up with it.

Over 3 years:

| year     | buys | buys_excess | candidates_excess | vs_candidates | peers_excess | vs_peers | buys_lost | candidates_lost | peers_lost |
| -------- | ---- | ----------- | ----------------- | ------------- | ------------ | -------- | --------- | --------------- | ---------- |
| 2005     | 22   | -13.53%     | -7.65%            | -5.88%        | -6.66%       | -6.87%   | 54.55%    | 51.93%          | 44.69%     |
| 2006     | 15   | -12.81%     | -9.20%            | -3.61%        | -6.22%       | -6.59%   | 73.33%    | 77.47%          | 75.94%     |
| 2007     | 13   | -5.22%      | -6.61%            | 1.38%         | -2.22%       | -3.00%   | 84.62%    | 69.62%          | 71.14%     |
| 2008     | 13   | 13.75%      | -1.41%            | 15.15%        | -0.74%       | 14.49%   | 30.77%    | 42.57%          | 44.52%     |
| 2009     | 11   | 17.10%      | -0.01%            | 17.11%        | 1.17%        | 15.93%   | 9.09%     | 24.96%          | 22.82%     |
| 2010     | 13   | 1.48%       | -5.91%            | 7.38%         | -1.81%       | 3.29%    | 7.69%     | 27.42%          | 19.93%     |
| 2011     | 12   | 6.61%       | -7.68%            | 14.29%        | -5.90%       | 12.51%   | 16.67%    | 27.47%          | 22.37%     |
| 2012     | 10   | -5.52%      | -7.07%            | 1.55%         | -4.50%       | -1.02%   | 10.00%    | 27.79%          | 21.15%     |
| 2013     | 15   | -12.33%     | -10.38%           | -1.95%        | -10.53%      | -1.80%   | 40.00%    | 39.52%          | 36.98%     |
| 2014     | 15   | -19.08%     | -11.40%           | -7.69%        | -7.48%       | -11.61%  | 40.00%    | 41.08%          | 35.91%     |
| 2015     | 12   | -0.63%      | -10.39%           | 9.75%         | -12.13%      | 11.50%   | 25.00%    | 37.61%          | 37.12%     |
| 2016     | 12   | 7.20%       | -9.18%            | 16.38%        | -6.51%       | 13.71%   | 25.00%    | 35.01%          | 30.74%     |
| 2017     | 13   | -25.35%     | -14.54%           | -10.81%       | -11.32%      | -14.02%  | 69.23%    | 50.60%          | 45.70%     |
| 2018     | 12   | -0.88%      | -11.65%           | 10.77%        | -8.87%       | 7.99%    | 16.67%    | 36.68%          | 33.02%     |
| 2019     | 18   | -8.37%      | -11.93%           | 3.56%         | -12.03%      | 3.66%    | 38.89%    | 39.82%          | 39.03%     |
| 2020     | 15   | -15.48%     | -8.77%            | -6.70%        | -3.93%       | -11.54%  | 40.00%    | 39.44%          | 30.34%     |
| 2021     | 17   | -20.29%     | -21.47%           | 1.19%         | -16.14%      | -4.15%   | 41.18%    | 56.31%          | 47.47%     |
| 2022     | 22   | -15.37%     | -22.27%           | 6.90%         | -19.67%      | 4.30%    | 27.27%    | 52.54%          | 46.48%     |
| 2023     | 20   | -29.59%     | -21.29%           | -8.30%        | -19.20%      | -10.39%  | 45.00%    | 46.03%          | 43.48%     |
| all buys | 280  | -9.06%      | -10.29%           | 1.22%         | -9.00%       | -0.07%   | 38.21%    | 44.04%          | 40.61%     |

Over 1 year:

| year     | buys | buys_excess | candidates_excess | vs_candidates | peers_excess | vs_peers | buys_lost | candidates_lost | peers_lost |
| -------- | ---- | ----------- | ----------------- | ------------- | ------------ | -------- | --------- | --------------- | ---------- |
| 2005     | 22   | 2.73%       | 5.25%             | -2.52%        | 1.64%        | 1.09%    | 31.82%    | 38.73%          | 40.54%     |
| 2006     | 15   | -2.35%      | -0.15%            | -2.20%        | 1.15%        | -3.50%   | 40.00%    | 38.08%          | 28.70%     |
| 2007     | 13   | -16.26%     | -7.00%            | -9.26%        | 1.28%        | -17.54%  | 92.31%    | 73.36%          | 66.89%     |
| 2008     | 13   | 29.24%      | 4.28%             | 24.97%        | 2.59%        | 26.65%   | 69.23%    | 73.80%          | 76.41%     |
| 2009     | 11   | 29.27%      | 31.66%            | -2.39%        | 25.27%       | 4.00%    | 9.09%     | 23.03%          | 21.63%     |
| 2010     | 13   | 9.36%       | 5.09%             | 4.27%         | 9.02%        | 0.33%    | 15.38%    | 33.28%          | 22.98%     |
| 2011     | 12   | -4.05%      | -7.55%            | 3.50%         | -6.50%       | 2.45%    | 33.33%    | 48.29%          | 44.23%     |
| 2012     | 10   | -4.00%      | 3.72%             | -7.71%        | 2.92%        | -6.92%   | 40.00%    | 27.49%          | 22.80%     |
| 2013     | 15   | -2.85%      | 1.72%             | -4.56%        | -0.34%       | -2.51%   | 20.00%    | 28.73%          | 25.62%     |
| 2014     | 15   | -14.26%     | -7.02%            | -7.25%        | -4.12%       | -10.15%  | 53.33%    | 47.37%          | 42.82%     |
| 2015     | 12   | -24.46%     | -9.45%            | -15.01%       | -9.26%       | -15.20%  | 66.67%    | 56.17%          | 50.38%     |
| 2016     | 12   | 10.89%      | 2.15%             | 8.74%         | -1.70%       | 12.59%   | 16.67%    | 30.43%          | 27.92%     |
| 2017     | 13   | -23.80%     | -1.39%            | -22.41%       | -0.27%       | -23.53%  | 46.15%    | 40.54%          | 35.31%     |
| 2018     | 12   | 0.23%       | -9.90%            | 10.13%        | -7.05%       | 7.28%    | 41.67%    | 53.76%          | 50.82%     |
| 2019     | 18   | 3.59%       | -9.73%            | 13.33%        | 6.47%        | -2.88%   | 50.00%    | 55.97%          | 54.46%     |
| 2020     | 15   | -7.46%      | 33.15%            | -40.61%       | 26.41%       | -33.87%  | 26.67%    | 22.31%          | 16.61%     |
| 2021     | 17   | -24.55%     | -16.35%           | -8.20%        | -12.98%      | -11.57%  | 70.59%    | 66.45%          | 64.63%     |
| 2022     | 22   | -2.47%      | -11.56%           | 9.09%         | -9.89%       | 7.41%    | 31.82%    | 58.37%          | 50.47%     |
| 2023     | 26   | -26.41%     | -17.92%           | -8.49%        | -21.32%      | -5.09%   | 38.46%    | 46.09%          | 44.64%     |
| 2024     | 15   | -8.57%      | -10.68%           | 2.11%         | -9.20%       | 0.63%    | 33.33%    | 53.22%          | 49.12%     |
| 2025     | 9    | 36.82%      | 10.29%            | 26.53%        | 4.37%        | 32.45%   | 55.56%    | 40.92%          | 46.67%     |
| all buys | 310  | -3.81%      | -0.84%            | -2.97%        | -1.34%       | -2.47%   | 41.61%    | 46.04%          | 42.81%     |

## Coverage & diagnostics

- rebalance months: 260; months with **no** qualifying candidate: 0; with fewer than top_k=10 candidates: 0; with no purchase: 60
- mean stocks in the point-in-time cross-section: 4063.3 (min 3639)
- mean after the per-model min_score floor: 4063.3 (min 3639)
- mean after the column filters: 4063.3 (min 3639)
- mean after the investability filter: 3244.4 (min 2912)
- mean with a tradable quote: 3164.5 (min 2860)
- holdings sold because they fell below the selling line (30): 316
- turnover: 144% of the portfolio sold a year, mean over the run; cash held: 0.0% of the portfolio, mean over the valuation dates
- forced delisting liquidations: 3 (final-print convention, sell cost applied)

## Assumptions (all of them)

- Execution at the trade date's total-return adjusted close (dividends implicitly reinvested), fractional shares, no market impact beyond the flat per-side cost.
- No taxes on dividends, sales or delistings, for either leg: a book held to the horizon and the benchmark are taxed alike in practice, a selling rule is not (decision 84).
- The benchmark is the bare index: no expense ratio is charged, which flatters it against a fund by roughly its expense ratio compounded over the window.
- Candidates need a print within 3 day(s) of the trade date; positions silent for 30+ days are liquidated at their final print (the upstream delisting convention).
- Signals use each stock's latest completed-quarter median-kind snapshot, at most 200 days old — up to a quarter-plus staler than a live inference run, and ranked within the snapshot's own quarter rather than the trade date's cross-section.
- Trade years inside a bundle's walk-forward folds use that year's fold model (trained purged/embargoed on years before it). Years past the last fold are served by **simulated year-end deployment refits**: the same config refit on every row whose label window was fully observable by Jan 1 of the trade year (+45d settlement lag) — data/manual.md §4 rule 7 applied point-in-time; no split tags are read and no test set exists (see the refit appendix).
- Those later trade years — and all valuation past the last fold — overlap the sealed holdout era. That is what a live simulation requires, but it makes this segment selection-toxic: results there are context; feeding them back into model or strategy selection erodes the holdout.

## Provenance

- backtest configurations tried against dataset `1.5.1`: 11 (this one included; every run is logged, failures too)
- fold definitions: `data/datasets/dataset_v1.5.1/split_folds.parquet` (frozen upstream; the buy window is the intersection of every bundle's fold years)
- model bundles:
- `factor_roc_greenblatt_3y_v151` — label `fwd_3y_cagr >= 0.0 & fwd_3y_max_drawdown_from_entry < 0.3` (3y), model `rank_factor`, config `ef0ded7417428fd3`, train run `05dc2c455efc`, folds 2005–2020; 2021–2026 served by year-end refits (from `experiments/models/factor_roc_greenblatt_3y_v151_05dc2c455efc`)

### Simulated year-end refits

One refit per (bundle, trade year) past that bundle's folds — trained on rows whose labels were observable by Jan 1, all snapshot kinds, delistings included, no split tags read. `source = cache` rows were reused from the refit cache (identical by construction: the cache key pins train config, dataset version, year, and label lag):

| bundle                        | trade_year | n_train_rows | effective_train_size | last_usable_snapshot | source |
| ----------------------------- | ---------- | ------------ | -------------------- | -------------------- | ------ |
| factor_roc_greenblatt_3y_v151 | 2021       | 1105684      | 38493.8000           | 2017-11-17           | cache  |
| factor_roc_greenblatt_3y_v151 | 2022       | 1149454      | 39914.7000           | 2018-11-16           | cache  |
| factor_roc_greenblatt_3y_v151 | 2023       | 1193792      | 41336                | 2019-11-15           | cache  |
| factor_roc_greenblatt_3y_v151 | 2024       | 1238172      | 42767.3000           | 2020-11-17           | cache  |
| factor_roc_greenblatt_3y_v151 | 2025       | 1289260      | 44618.4000           | 2021-11-17           | cache  |
| factor_roc_greenblatt_3y_v151 | 2026       | 1344427      | 46562.4000           | 2022-11-17           | cache  |

### Artifacts

- equity_curve: `reports/backtest/bt89_roc_n10_l30_f5cdc5be8a8f54d5_equity.csv`
- trades: `reports/backtest/bt89_roc_n10_l30_f5cdc5be8a8f54d5_trades.csv`
- rebalances: `reports/backtest/bt89_roc_n10_l30_f5cdc5be8a8f54d5_rebalances.csv`
- equity_plot: `reports/backtest/bt89_roc_n10_l30_f5cdc5be8a8f54d5_equity.png`
