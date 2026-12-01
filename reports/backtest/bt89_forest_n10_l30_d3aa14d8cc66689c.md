# Portfolio backtest — bt89_forest_n10_l30

- run `7d09ab810b64`, git `d730489ca77ced32fe1c9f823c6f5409a3323bb0`, backtest config `d3aa14d8cc66689c`
- dataset `1.5.1` (sha256 `225174868902e363fa8e78a42edfd661fb67fdaaac0fa5b03d073524d2776682`), price panel `prices_v1.0` (benchmark `SPY`)
- buy window: 2005–2026 (last buy 2026-08-21), valuation through 2026-08-21; trade years past a bundle's walk-forward folds are served by `model_update = "refit"` (see the bundle list below)
- both legs start with 10,000.00 on the first trading day and receive nothing more; the strategy trades on the first trading day of each month, the benchmark is bought once, in fractional shares, and held

**These are simulated, cost-adjusted paper results under the assumptions below — not live performance.** Scores come from walk-forward fold models (each trade year scored by a model trained, purged and embargoed, on years before it); deployment bundles are never backtested.

## Headline

| leg       | initial_cash | final_value | cagr   | max_drawdown | costs_paid |
| --------- | ------------ | ----------- | ------ | ------------ | ---------- |
| strategy  | 10,000.00    | 83,841.15   | 10.33% | -35.67%      | 7,268.91   |
| benchmark | 10,000.00    | 94,388.84   | 10.94% | -52.91%      | 0.00       |

`cagr` is the annual growth of the starting sum into the final value, the metric of record. Not comparable with reports written before decision 87, whose legs received monthly deposits and whose `cagr` was money-weighted.

## By period

| period                | cagr   | benchmark_cagr | drawdown | benchmark_drawdown |
| --------------------- | ------ | -------------- | -------- | ------------------ |
| whole run             | 10.33% | 10.94%         | -35.67%  | -52.91%            |
| through 2020 (judged) | 10.74% | 9.41%          | -35.67%  | -52.91%            |
| from 2021 (context)   | 9.18%  | 15.38%         | -13.33%  | -22.37%            |

One continuous run, split at the first valuation of 2021. A portfolio is judged on the years through 2020; the later years are context (decision 85.1).

## Per-year results (era slice)

| year              | strategy | benchmark | excess  | n_buys | mean_pick_score |
| ----------------- | -------- | --------- | ------- | ------ | --------------- |
| 2005              | 11.54%   | 7.18%     | 4.37%   | 17     | -60.5294        |
| 2006              | 20.93%   | 13.64%    | 7.28%   | 8      | -68.1250        |
| 2007              | -5.40%   | 4.40%     | -9.81%  | 14     | -31.0714        |
| 2008 (GFC)        | -12.67%  | -34.33%   | 21.66%  | 9      | -23.5556        |
| 2009 (GFC)        | 18.80%   | 24.75%    | -5.95%  | 17     | -24.8235        |
| 2010              | 19.97%   | 14.31%    | 5.67%   | 10     | -23.4000        |
| 2011              | 15.19%   | 2.45%     | 12.74%  | 18     | -21.9444        |
| 2012              | 13.57%   | 17.10%    | -3.53%  | 18     | -27.7778        |
| 2013              | 14.19%   | 27.76%    | -13.57% | 21     | -16.1429        |
| 2014              | 16.36%   | 14.50%    | 1.86%   | 16     | -10.5000        |
| 2015              | 5.05%    | -0.11%    | 5.16%   | 15     | -12.2000        |
| 2016              | 13.79%   | 14.46%    | -0.67%  | 17     | -16.5882        |
| 2017              | 21.06%   | 21.64%    | -0.58%  | 15     | -11.9333        |
| 2018              | 6.19%    | -5.14%    | 11.33%  | 18     | -22.7778        |
| 2019              | 22.18%   | 32.31%    | -10.13% | 9      | -24.5556        |
| 2020 (COVID)      | -1.30%   | 15.68%    | -16.98% | 16     | -14.6250        |
| 2021              | 29.64%   | 31.28%    | -1.64%  | 12     | -9              |
| 2022 (rate-shock) | -7.21%   | -18.99%   | 11.77%  | 12     | -14.8333        |
| 2023              | 5.00%    | 26.01%    | -21.01% | 10     | -14.1000        |
| 2024              | 12.48%   | 25.28%    | -12.80% | 11     | -8              |
| 2025              | 8.88%    | 18.22%    | -9.34%  | 11     | -9.9091         |
| 2026              | 5.94%    | 12.68%    | -6.74%  | 15     | -10.5333        |

**Defensive hypothesis:** Benchmark down-years in window: 4; strategy lost less (positive excess) in 4 of them. See the tagged rows above — few, correlated observations, wide uncertainty.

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
| Utilities              | 41   | 13.27% |
| Real Estate            | 39   | 12.62% |
| Industrials            | 39   | 12.62% |
| Healthcare             | 39   | 12.62% |
| Consumer Cyclical      | 31   | 10.03% |
| Consumer Defensive     | 31   | 10.03% |
| Energy                 | 23   | 7.44%  |
| Communication Services | 21   | 6.80%  |
| Technology             | 20   | 6.47%  |
| Financial Services     | 15   | 4.85%  |
| Basic Materials        | 10   | 3.24%  |

| year | buys | stocks | groups | largest_group          | largest_share |
| ---- | ---- | ------ | ------ | ---------------------- | ------------- |
| 2005 | 17   | 15     | 9      | Technology             | 17.65%        |
| 2006 | 8    | 8      | 5      | Energy                 | 25.00%        |
| 2007 | 14   | 14     | 9      | Financial Services     | 21.43%        |
| 2008 | 9    | 9      | 5      | Utilities              | 33.33%        |
| 2009 | 17   | 16     | 6      | Consumer Defensive     | 23.53%        |
| 2010 | 10   | 10     | 7      | Healthcare             | 20.00%        |
| 2011 | 18   | 17     | 8      | Consumer Defensive     | 22.22%        |
| 2012 | 18   | 15     | 8      | Energy                 | 22.22%        |
| 2013 | 21   | 19     | 9      | Industrials            | 19.05%        |
| 2014 | 16   | 16     | 8      | Industrials            | 31.25%        |
| 2015 | 15   | 15     | 8      | Industrials            | 26.67%        |
| 2016 | 17   | 17     | 9      | Real Estate            | 23.53%        |
| 2017 | 15   | 14     | 7      | Communication Services | 26.67%        |
| 2018 | 18   | 17     | 8      | Industrials            | 22.22%        |
| 2019 | 9    | 9      | 7      | Consumer Cyclical      | 33.33%        |
| 2020 | 16   | 15     | 7      | Consumer Defensive     | 25.00%        |
| 2021 | 12   | 12     | 6      | Real Estate            | 33.33%        |
| 2022 | 12   | 12     | 6      | Healthcare             | 25.00%        |
| 2023 | 10   | 10     | 6      | Healthcare             | 30.00%        |
| 2024 | 11   | 10     | 8      | Healthcare             | 18.18%        |
| 2025 | 11   | 10     | 7      | Consumer Cyclical      | 27.27%        |
| 2026 | 15   | 15     | 8      | Healthcare             | 20.00%        |

## What the buys went on to do

Every buy read on its own, over the 1, 3 years after its trade date, from the price panel: `mean_excess` and `median_excess` are the buys' annualized return minus the benchmark's over the same dates, `beat` the share above it, `lost` the share with a negative return, `early_exit` the share that stopped printing before the horizon (they exit at the final print and the proceeds ride the benchmark to the horizon, as a portfolio reinvests what an acquisition pays out). `n` counts the buys whose horizon ends inside the valuation window. One buy that opened a position, one vote, no costs, and read to the horizon whether or not the portfolio held it that long: this reads the selection, where the headline reads the portfolio.

| year     | buys | n_1y | mean_excess_1y | median_excess_1y | beat_1y | lost_1y | early_exit_1y | n_3y | mean_excess_3y | median_excess_3y | beat_3y | lost_3y | early_exit_3y |
| -------- | ---- | ---- | -------------- | ---------------- | ------- | ------- | ------------- | ---- | -------------- | ---------------- | ------- | ------- | ------------- |
| 2005     | 17   | 17   | 1.36%          | -5.88%           | 41.18%  | 41.18%  | 0.00%         | 17   | -2.46%         | -4.49%           | 41.18%  | 35.29%  | 17.65%        |
| 2006     | 8    | 8    | 12.09%         | 2.93%            | 75.00%  | 0.00%   | 37.50%        | 8    | 4.71%          | 3.60%            | 62.50%  | 75.00%  | 50.00%        |
| 2007     | 14   | 14   | -0.80%         | 4.36%            | 57.14%  | 78.57%  | 7.14%         | 14   | 5.16%          | 9.58%            | 64.29%  | 42.86%  | 7.14%         |
| 2008     | 9    | 9    | 10.70%         | 8.33%            | 88.89%  | 88.89%  | 0.00%         | 9    | 3.73%          | 7.80%            | 66.67%  | 22.22%  | 11.11%        |
| 2009     | 17   | 17   | 2.48%          | -4.54%           | 47.06%  | 5.88%   | 5.88%         | 17   | 6.03%          | 4.99%            | 76.47%  | 0.00%   | 5.88%         |
| 2010     | 10   | 10   | 9.01%          | 8.73%            | 90.00%  | 10.00%  | 0.00%         | 10   | 4.09%          | 3.74%            | 80.00%  | 10.00%  | 10.00%        |
| 2011     | 18   | 18   | -0.60%         | 2.66%            | 55.56%  | 27.78%  | 0.00%         | 18   | -5.02%         | -6.94%           | 22.22%  | 11.11%  | 0.00%         |
| 2012     | 18   | 18   | 4.75%          | 1.40%            | 50.00%  | 11.11%  | 0.00%         | 18   | 0.09%          | 1.33%            | 55.56%  | 0.00%   | 0.00%         |
| 2013     | 21   | 21   | -5.21%         | -6.40%           | 42.86%  | 9.52%   | 4.76%         | 21   | 2.24%          | 1.42%            | 57.14%  | 0.00%   | 14.29%        |
| 2014     | 16   | 16   | 4.10%          | 6.26%            | 68.75%  | 12.50%  | 0.00%         | 16   | 2.22%          | 2.41%            | 62.50%  | 12.50%  | 6.25%         |
| 2015     | 15   | 15   | 6.87%          | 4.24%            | 86.67%  | 6.67%   | 13.33%        | 15   | 0.19%          | 2.57%            | 66.67%  | 13.33%  | 13.33%        |
| 2016     | 17   | 17   | -3.62%         | -5.52%           | 35.29%  | 23.53%  | 0.00%         | 17   | -1.80%         | -0.27%           | 47.06%  | 17.65%  | 0.00%         |
| 2017     | 15   | 15   | -3.53%         | -9.11%           | 40.00%  | 40.00%  | 0.00%         | 15   | -0.85%         | -0.60%           | 46.67%  | 26.67%  | 6.67%         |
| 2018     | 18   | 18   | 14.36%         | 13.93%           | 77.78%  | 5.56%   | 16.67%        | 18   | -1.44%         | 0.69%            | 50.00%  | 5.56%   | 16.67%        |
| 2019     | 9    | 9    | -17.10%        | -9.44%           | 22.22%  | 55.56%  | 0.00%         | 9    | -10.58%        | -11.31%          | 0.00%   | 33.33%  | 0.00%         |
| 2020     | 16   | 16   | -21.14%        | -25.83%          | 6.25%   | 18.75%  | 6.25%         | 16   | -6.38%         | -4.78%           | 25.00%  | 18.75%  | 12.50%        |
| 2021     | 12   | 12   | 3.27%          | 8.78%            | 58.33%  | 41.67%  | 0.00%         | 12   | -6.71%         | -5.51%           | 16.67%  | 33.33%  | 0.00%         |
| 2022     | 12   | 12   | -9.98%         | -13.91%          | 25.00%  | 75.00%  | 8.33%         | 12   | -8.59%         | -10.19%          | 16.67%  | 25.00%  | 8.33%         |
| 2023     | 10   | 10   | -13.88%        | -15.66%          | 20.00%  | 20.00%  | 0.00%         | 5    | -16.34%        | -12.80%          | 0.00%   | 20.00%  | 0.00%         |
| 2024     | 11   | 11   | 3.67%          | 1.46%            | 63.64%  | 9.09%   | 0.00%         | 0    | —              | —                | —       | —       | —             |
| 2025     | 11   | 10   | -14.23%        | -12.46%          | 30.00%  | 30.00%  | 10.00%        | 0    | —              | —                | —       | —       | —             |
| 2026     | 15   | 0    | —              | —                | —       | —       | —             | 0    | —              | —                | —       | —       | —             |
| all buys | 309  | 293  | -0.68%         | 0.78%            | 50.85%  | 26.96%  | 4.78%         | 267  | -1.09%         | -0.63%           | 47.19%  | 18.35%  | 8.99%         |

### Against the stocks they were chosen from

The same reading for every candidate of every rebalance (each stock that passed the screens and had a quote), equal-weighted: `candidates_excess` is their mean annualized return minus the benchmark's, `vs_candidates` the buys' mean minus theirs, `*_lost` the shares with a negative return. `peers_excess` is the mean, over the buys, of the candidates of the same rebalance in the same band of `log_marketcap_rank` (20 bands), and `vs_peers` the buys' mean lead over them. **Read `vs_peers` for the selection.** Against a capitalization-weighted benchmark the average small stock trails by a wide margin in every period, so a ranking that only prefers large companies beats `candidates` without choosing well among them; and when `candidates_excess` and `peers_excess` are far below zero, the benchmark outran equal-weighted stocks of every kind and no equal-weighted selection from this universe kept up with it.

Over 3 years:

| year     | buys | buys_excess | candidates_excess | vs_candidates | peers_excess | vs_peers | buys_lost | candidates_lost | peers_lost |
| -------- | ---- | ----------- | ----------------- | ------------- | ------------ | -------- | --------- | --------------- | ---------- |
| 2005     | 17   | -2.46%      | -7.65%            | 5.19%         | -1.94%       | -0.52%   | 35.29%    | 51.93%          | 39.35%     |
| 2006     | 8    | 4.71%       | -9.20%            | 13.91%        | -3.85%       | 8.56%    | 75.00%    | 77.47%          | 73.29%     |
| 2007     | 14   | 5.16%       | -6.61%            | 11.77%        | -0.08%       | 5.24%    | 42.86%    | 69.62%          | 65.34%     |
| 2008     | 9    | 3.73%       | -1.41%            | 5.14%         | -1.54%       | 5.27%    | 22.22%    | 42.57%          | 45.39%     |
| 2009     | 17   | 6.03%       | -0.01%            | 6.04%         | 3.16%        | 2.87%    | 0.00%     | 24.96%          | 12.78%     |
| 2010     | 10   | 4.09%       | -5.91%            | 9.99%         | -1.29%       | 5.38%    | 10.00%    | 27.42%          | 17.11%     |
| 2011     | 18   | -5.02%      | -7.68%            | 2.66%         | -1.99%       | -3.03%   | 11.11%    | 27.47%          | 13.74%     |
| 2012     | 18   | 0.09%       | -7.07%            | 7.16%         | -2.44%       | 2.54%    | 0.00%     | 27.79%          | 17.08%     |
| 2013     | 21   | 2.24%       | -10.38%           | 12.62%        | -3.40%       | 5.64%    | 0.00%     | 39.52%          | 22.93%     |
| 2014     | 16   | 2.22%       | -11.40%           | 13.62%        | -3.89%       | 6.11%    | 12.50%    | 41.08%          | 27.58%     |
| 2015     | 15   | 0.19%       | -10.39%           | 10.58%        | -4.35%       | 4.54%    | 13.33%    | 37.61%          | 23.96%     |
| 2016     | 17   | -1.80%      | -9.18%            | 7.38%         | -3.41%       | 1.61%    | 17.65%    | 35.01%          | 23.79%     |
| 2017     | 15   | -0.85%      | -14.54%           | 13.69%        | -5.74%       | 4.90%    | 26.67%    | 50.60%          | 38.11%     |
| 2018     | 18   | -1.44%      | -11.65%           | 10.21%        | -4.74%       | 3.30%    | 5.56%     | 36.68%          | 22.95%     |
| 2019     | 9    | -10.58%     | -11.93%           | 1.35%         | -5.84%       | -4.74%   | 33.33%    | 39.82%          | 26.27%     |
| 2020     | 16   | -6.38%      | -8.77%            | 2.39%         | -2.92%       | -3.46%   | 18.75%    | 39.44%          | 26.77%     |
| 2021     | 12   | -6.71%      | -21.47%           | 14.76%        | -9.61%       | 2.89%    | 33.33%    | 56.31%          | 41.55%     |
| 2022     | 12   | -8.59%      | -22.27%           | 13.68%        | -8.14%       | -0.44%   | 25.00%    | 52.54%          | 36.05%     |
| 2023     | 5    | -16.34%     | -21.29%           | 4.95%         | -11.18%      | -5.16%   | 20.00%    | 46.03%          | 29.88%     |
| all buys | 267  | -1.09%      | -10.29%           | 9.20%         | -3.42%       | 2.34%    | 18.35%    | 44.04%          | 29.73%     |

Over 1 year:

| year     | buys | buys_excess | candidates_excess | vs_candidates | peers_excess | vs_peers | buys_lost | candidates_lost | peers_lost |
| -------- | ---- | ----------- | ----------------- | ------------- | ------------ | -------- | --------- | --------------- | ---------- |
| 2005     | 17   | 1.36%       | 5.25%             | -3.89%        | 3.53%        | -2.16%   | 41.18%    | 38.73%          | 34.35%     |
| 2006     | 8    | 12.09%      | -0.15%            | 12.24%        | -0.47%       | 12.56%   | 0.00%     | 38.08%          | 27.13%     |
| 2007     | 14   | -0.80%      | -7.00%            | 6.20%         | 0.74%        | -1.54%   | 78.57%    | 73.36%          | 68.48%     |
| 2008     | 9    | 10.70%      | 4.28%             | 6.43%         | -3.30%       | 14.01%   | 88.89%    | 73.80%          | 89.54%     |
| 2009     | 17   | 2.48%       | 31.66%            | -29.17%       | 16.16%       | -13.68%  | 5.88%     | 23.03%          | 14.55%     |
| 2010     | 10   | 9.01%       | 5.09%             | 3.92%         | 7.93%        | 1.09%    | 10.00%    | 33.28%          | 25.03%     |
| 2011     | 18   | -0.60%      | -7.55%            | 6.95%         | -3.19%       | 2.59%    | 27.78%    | 48.29%          | 36.66%     |
| 2012     | 18   | 4.75%       | 3.72%             | 1.03%         | 3.62%        | 1.12%    | 11.11%    | 27.49%          | 18.55%     |
| 2013     | 21   | -5.21%      | 1.72%             | -6.92%        | 1.48%        | -6.69%   | 9.52%     | 28.73%          | 13.61%     |
| 2014     | 16   | 4.10%       | -7.02%            | 11.12%        | -0.85%       | 4.95%    | 12.50%    | 47.37%          | 33.32%     |
| 2015     | 15   | 6.87%       | -9.45%            | 16.32%        | -3.19%       | 10.06%   | 6.67%     | 56.17%          | 40.59%     |
| 2016     | 17   | -3.62%      | 2.15%             | -5.76%        | -1.11%       | -2.51%   | 23.53%    | 30.43%          | 24.04%     |
| 2017     | 15   | -3.53%      | -1.39%            | -2.13%        | -0.72%       | -2.80%   | 40.00%    | 40.54%          | 30.54%     |
| 2018     | 18   | 14.36%      | -9.90%            | 24.26%        | -1.60%       | 15.96%   | 5.56%     | 53.76%          | 46.36%     |
| 2019     | 9    | -17.10%     | -9.73%            | -7.37%        | -7.87%       | -9.23%   | 55.56%    | 55.97%          | 52.88%     |
| 2020     | 16   | -21.14%     | 33.15%            | -54.29%       | 8.85%        | -29.98%  | 18.75%    | 22.31%          | 16.25%     |
| 2021     | 12   | 3.27%       | -16.35%           | 19.62%        | -8.30%       | 11.57%   | 41.67%    | 66.45%          | 54.22%     |
| 2022     | 12   | -9.98%      | -11.56%           | 1.58%         | -1.26%       | -8.72%   | 75.00%    | 58.37%          | 50.13%     |
| 2023     | 10   | -13.88%     | -17.92%           | 4.04%         | -8.32%       | -5.56%   | 20.00%    | 46.09%          | 24.65%     |
| 2024     | 11   | 3.67%       | -10.68%           | 14.35%        | -2.72%       | 6.39%    | 9.09%     | 53.22%          | 37.10%     |
| 2025     | 10   | -14.23%     | 10.29%            | -24.52%       | 3.37%        | -17.61%  | 30.00%    | 40.92%          | 36.12%     |
| all buys | 293  | -0.68%      | -0.84%            | 0.16%         | 0.64%        | -1.31%   | 26.96%    | 46.04%          | 34.78%     |

## Coverage & diagnostics

- rebalance months: 260; months with **no** qualifying candidate: 0; with fewer than top_k=10 candidates: 0; with no purchase: 70
- mean stocks in the point-in-time cross-section: 4063.3 (min 3639)
- mean after the per-model min_score floor: 4063.3 (min 3639)
- mean after the column filters: 4063.3 (min 3639)
- mean after the investability filter: 3244.4 (min 2912)
- mean with a tradable quote: 3164.5 (min 2860)
- holdings sold because they fell below the selling line (30): 299
- turnover: 134% of the portfolio sold a year, mean over the run; cash held: 0.0% of the portfolio, mean over the valuation dates
- forced delisting liquidations: 0 (final-print convention, sell cost applied)

## Assumptions (all of them)

- Execution at the trade date's total-return adjusted close (dividends implicitly reinvested), fractional shares, no market impact beyond the flat per-side cost.
- No taxes on dividends, sales or delistings, for either leg: a book held to the horizon and the benchmark are taxed alike in practice, a selling rule is not (decision 84).
- The benchmark is the bare index: no expense ratio is charged, which flatters it against a fund by roughly its expense ratio compounded over the window.
- Candidates need a print within 3 day(s) of the trade date; positions silent for 30+ days are liquidated at their final print (the upstream delisting convention).
- Signals use each stock's latest completed-quarter median-kind snapshot, at most 200 days old — up to a quarter-plus staler than a live inference run, and ranked within the snapshot's own quarter rather than the trade date's cross-section.
- Trade years inside a bundle's walk-forward folds use that year's fold model (trained purged/embargoed on years before it). Years past the last fold are served by **simulated year-end deployment refits**: the same config refit on every row whose label window was fully observable by Jan 1 of the trade year (+45d settlement lag) — data/manual.md §4 rule 7 applied point-in-time; no split tags are read and no test set exists (see the refit appendix).
- Those later trade years — and all valuation past the last fold — overlap the sealed holdout era. That is what a live simulation requires, but it makes this segment selection-toxic: results there are context; feeding them back into model or strategy selection erodes the holdout.

## Provenance

- backtest configurations tried against dataset `1.5.1`: 13 (this one included; every run is logged, failures too)
- fold definitions: `data/datasets/dataset_v1.5.1/split_folds.parquet` (frozen upstream; the buy window is the intersection of every bundle's fold years)
- model bundles:
- `forest_nonloser_dd30_3y_v151` — label `fwd_3y_cagr >= 0.0 & fwd_3y_max_drawdown_from_entry < 0.3` (3y), model `random_forest`, config `18622748bbbb3719`, train run `3ae9c4fdd685`, folds 2005–2020; 2021–2026 served by year-end refits (from `experiments/models/forest_nonloser_dd30_3y_v151_3ae9c4fdd685`)

### Simulated year-end refits

One refit per (bundle, trade year) past that bundle's folds — trained on rows whose labels were observable by Jan 1, all snapshot kinds, delistings included, no split tags read. `source = cache` rows were reused from the refit cache (identical by construction: the cache key pins train config, dataset version, year, and label lag):

| bundle                       | trade_year | n_train_rows | effective_train_size | last_usable_snapshot | source |
| ---------------------------- | ---------- | ------------ | -------------------- | -------------------- | ------ |
| forest_nonloser_dd30_3y_v151 | 2021       | 1105684      | 38493.8000           | 2017-11-17           | cache  |
| forest_nonloser_dd30_3y_v151 | 2022       | 1149454      | 39914.7000           | 2018-11-16           | cache  |
| forest_nonloser_dd30_3y_v151 | 2023       | 1193792      | 41336                | 2019-11-15           | cache  |
| forest_nonloser_dd30_3y_v151 | 2024       | 1238172      | 42767.3000           | 2020-11-17           | cache  |
| forest_nonloser_dd30_3y_v151 | 2025       | 1289260      | 44618.4000           | 2021-11-17           | cache  |
| forest_nonloser_dd30_3y_v151 | 2026       | 1344427      | 46562.4000           | 2022-11-17           | cache  |

### Artifacts

- equity_curve: `reports/backtest/bt89_forest_n10_l30_d3aa14d8cc66689c_equity.csv`
- trades: `reports/backtest/bt89_forest_n10_l30_d3aa14d8cc66689c_trades.csv`
- rebalances: `reports/backtest/bt89_forest_n10_l30_d3aa14d8cc66689c_rebalances.csv`
- equity_plot: `reports/backtest/bt89_forest_n10_l30_d3aa14d8cc66689c_equity.png`
