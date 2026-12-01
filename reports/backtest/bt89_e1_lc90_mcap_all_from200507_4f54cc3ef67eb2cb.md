# Portfolio backtest — bt89_e1_lc90_mcap_all_from200507

- run `a7eb38d2ece8`, git `f1254ada47222422bee21c4443ff3f3138da4501`, backtest config `4f54cc3ef67eb2cb`
- dataset `1.5.1` (sha256 `225174868902e363fa8e78a42edfd661fb67fdaaac0fa5b03d073524d2776682`), price panel `prices_v1.0` (benchmark `SPY`)
- buy window: 2005–2026 (last buy 2026-08-21), valuation through 2026-08-21; trade years past a bundle's walk-forward folds are served by `model_update = "refit"` (see the bundle list below)
- both legs start with 10,000.00 on the first trading day and receive nothing more; the strategy trades on the first trading day of each month, the benchmark is bought once, in fractional shares, and held

**These are simulated, cost-adjusted paper results under the assumptions below — not live performance.** Scores come from walk-forward fold models (each trade year scored by a model trained, purged and embargoed, on years before it); deployment bundles are never backtested.

## Headline

| leg       | initial_cash | final_value | cagr   | max_drawdown | costs_paid |
| --------- | ------------ | ----------- | ------ | ------------ | ---------- |
| strategy  | 10,000.00    | 108,877.07  | 11.96% | -45.74%      | 154.07     |
| benchmark | 10,000.00    | 94,244.78   | 11.20% | -52.91%      | 0.00       |

`cagr` is the annual growth of the starting sum into the final value, the metric of record. Not comparable with reports written before decision 87, whose legs received monthly deposits and whose `cagr` was money-weighted.

## By period

| period                | cagr   | benchmark_cagr | drawdown | benchmark_drawdown |
| --------------------- | ------ | -------------- | -------- | ------------------ |
| whole run             | 11.96% | 11.20%         | -45.74%  | -52.91%            |
| through 2020 (judged) | 10.90% | 9.72%          | -45.74%  | -52.91%            |
| from 2021 (context)   | 14.93% | 15.38%         | -20.94%  | -22.37%            |

One continuous run, split at the first valuation of 2021. A portfolio is judged on the years through 2020; the later years are context (decision 85.1).

## Per-year results (era slice)

| year              | strategy | benchmark | excess | n_buys | mean_pick_score |
| ----------------- | -------- | --------- | ------ | ------ | --------------- |
| 2005              | 6.27%    | 7.01%     | -0.74% | 470    | -226.2894       |
| 2006              | 13.39%   | 13.64%    | -0.25% | 74     | -190.2568       |
| 2007              | 11.34%   | 4.40%     | 6.94%  | 72     | -195.2222       |
| 2008 (GFC)        | -29.43%  | -34.33%   | 4.90%  | 79     | -149.9620       |
| 2009 (GFC)        | 25.78%   | 24.75%    | 1.03%  | 105    | -212.1619       |
| 2010              | 15.08%   | 14.31%    | 0.77%  | 59     | -164.9322       |
| 2011              | 6.34%    | 2.45%     | 3.89%  | 59     | -176.0678       |
| 2012              | 15.50%   | 17.10%    | -1.60% | 56     | -175.2321       |
| 2013              | 26.46%   | 27.76%    | -1.30% | 50     | -166.0600       |
| 2014              | 14.42%   | 14.50%    | -0.08% | 63     | -158.2381       |
| 2015              | -0.23%   | -0.11%    | -0.12% | 73     | -167.9452       |
| 2016              | 13.27%   | 14.46%    | -1.19% | 69     | -200.9710       |
| 2017              | 20.65%   | 21.64%    | -0.99% | 47     | -203.2128       |
| 2018              | -3.98%   | -5.14%    | 1.16%  | 56     | -110.9821       |
| 2019              | 31.68%   | 32.31%    | -0.64% | 70     | -194.7286       |
| 2020 (COVID)      | 18.53%   | 15.68%    | 2.85%  | 82     | -170.9878       |
| 2021              | 29.83%   | 31.28%    | -1.44% | 100    | -190.4300       |
| 2022 (rate-shock) | -16.48%  | -18.99%   | 2.50%  | 78     | -200.8462       |
| 2023              | 23.78%   | 26.01%    | -2.24% | 44     | -201.7955       |
| 2024              | 21.51%   | 25.28%    | -3.77% | 48     | -154.5208       |
| 2025              | 17.51%   | 18.22%    | -0.71% | 45     | -163.7111       |
| 2026              | 14.15%   | 12.68%    | 1.47%  | 57     | -148.1754       |

**Defensive hypothesis:** Benchmark down-years in window: 4; strategy lost less (positive excess) in 3 of them. See the tagged rows above — few, correlated observations, wide uncertainty.

## Strategy definition

- signal: 1 walk-forward model(s), combined by `mean_rank`

- filters (NULL fails any screen):
- (none)
- investability filter:
- `dollar_volume_3m_rank >= 0.2`
- `log_marketcap_rank >= 0.9`
- selection: top 10000 by combined score, `marketcap`-weighted; strategy `hold_top_k`
- a holding is sold once it is no longer among the month's top 10000; one that still is, is never sold or trimmed, so weights drift. Cash buys the new picks towards their target weights first, then tops up holdings below theirs
- costs: 35.0 bps per side (benchmark 0.0 bps)

## What was bought, by `sector`

Shares of the number of buys. A portfolio whose buys sit in one group is one bet, however many stocks it holds.

| group                  | buys | share  |
| ---------------------- | ---- | ------ |
| Technology             | 337  | 18.16% |
| Consumer Cyclical      | 267  | 14.39% |
| Industrials            | 262  | 14.12% |
| Energy                 | 206  | 11.10% |
| Healthcare             | 202  | 10.88% |
| Communication Services | 133  | 7.17%  |
| Consumer Defensive     | 132  | 7.11%  |
| Basic Materials        | 102  | 5.50%  |
| Real Estate            | 100  | 5.39%  |
| Utilities              | 90   | 4.85%  |
| Financial Services     | 25   | 1.35%  |

| year | buys | stocks | groups | largest_group     | largest_share |
| ---- | ---- | ------ | ------ | ----------------- | ------------- |
| 2005 | 470  | 470    | 11     | Consumer Cyclical | 15.32%        |
| 2006 | 74   | 71     | 11     | Technology        | 21.62%        |
| 2007 | 72   | 69     | 11     | Energy            | 19.44%        |
| 2008 | 79   | 73     | 11     | Energy            | 21.52%        |
| 2009 | 105  | 102    | 11     | Consumer Cyclical | 19.05%        |
| 2010 | 59   | 57     | 11     | Energy            | 18.64%        |
| 2011 | 59   | 58     | 11     | Energy            | 23.73%        |
| 2012 | 56   | 54     | 11     | Energy            | 16.07%        |
| 2013 | 50   | 48     | 11     | Consumer Cyclical | 18.00%        |
| 2014 | 63   | 59     | 10     | Energy            | 23.81%        |
| 2015 | 73   | 73     | 10     | Healthcare        | 21.92%        |
| 2016 | 69   | 65     | 10     | Energy            | 17.39%        |
| 2017 | 47   | 46     | 11     | Consumer Cyclical | 19.15%        |
| 2018 | 56   | 55     | 11     | Technology        | 25.00%        |
| 2019 | 70   | 68     | 11     | Technology        | 28.57%        |
| 2020 | 82   | 80     | 8      | Technology        | 32.93%        |
| 2021 | 100  | 97     | 9      | Technology        | 25.00%        |
| 2022 | 78   | 76     | 11     | Technology        | 16.67%        |
| 2023 | 44   | 43     | 9      | Industrials       | 22.73%        |
| 2024 | 48   | 46     | 10     | Technology        | 25.00%        |
| 2025 | 45   | 45     | 9      | Technology        | 37.78%        |
| 2026 | 57   | 56     | 10     | Industrials       | 29.82%        |

## What the buys went on to do

Every buy read on its own, over the 1, 3 years after its trade date, from the price panel: `mean_excess` and `median_excess` are the buys' annualized return minus the benchmark's over the same dates, `beat` the share above it, `lost` the share with a negative return, `early_exit` the share that stopped printing before the horizon (they exit at the final print and the proceeds ride the benchmark to the horizon, as a portfolio reinvests what an acquisition pays out). `n` counts the buys whose horizon ends inside the valuation window. One buy that opened a position, one vote, no costs, and read to the horizon whether or not the portfolio held it that long: this reads the selection, where the headline reads the portfolio.

| year     | buys | n_1y | mean_excess_1y | median_excess_1y | beat_1y | lost_1y | early_exit_1y | n_3y | mean_excess_3y | median_excess_3y | beat_3y | lost_3y | early_exit_3y |
| -------- | ---- | ---- | -------------- | ---------------- | ------- | ------- | ------------- | ---- | -------------- | ---------------- | ------- | ------- | ------------- |
| 2005     | 470  | 470  | 4.08%          | -0.29%           | 49.57%  | 31.06%  | 4.89%         | 470  | 1.35%          | 0.73%            | 51.28%  | 37.23%  | 12.13%        |
| 2006     | 74   | 74   | 1.84%          | -2.71%           | 43.24%  | 29.73%  | 6.76%         | 74   | -5.81%         | -4.33%           | 43.24%  | 75.68%  | 13.51%        |
| 2007     | 72   | 72   | 4.61%          | 1.01%            | 51.39%  | 65.28%  | 8.33%         | 72   | -1.37%         | -0.14%           | 48.61%  | 70.83%  | 11.11%        |
| 2008     | 79   | 79   | -9.77%         | -10.58%          | 30.38%  | 88.61%  | 6.33%         | 79   | -0.14%         | 4.66%            | 54.43%  | 45.57%  | 11.39%        |
| 2009     | 105  | 105  | 7.96%          | -2.92%           | 47.62%  | 12.38%  | 1.90%         | 105  | 2.95%          | 3.70%            | 60.00%  | 16.19%  | 8.57%         |
| 2010     | 59   | 59   | 16.00%         | 12.78%           | 71.19%  | 15.25%  | 5.08%         | 59   | -2.17%         | 0.50%            | 52.54%  | 15.25%  | 5.08%         |
| 2011     | 59   | 59   | -0.99%         | -2.85%           | 42.37%  | 37.29%  | 11.86%        | 59   | -1.41%         | -0.72%           | 42.37%  | 10.17%  | 13.56%        |
| 2012     | 56   | 56   | -3.04%         | -6.85%           | 39.29%  | 28.57%  | 0.00%         | 56   | -4.10%         | -1.95%           | 46.43%  | 23.21%  | 7.14%         |
| 2013     | 50   | 50   | 5.61%          | -3.21%           | 48.00%  | 14.00%  | 4.00%         | 50   | -0.83%         | -0.86%           | 48.00%  | 26.00%  | 8.00%         |
| 2014     | 63   | 63   | -4.57%         | -3.72%           | 46.03%  | 44.44%  | 4.76%         | 63   | -6.91%         | -3.74%           | 34.92%  | 39.68%  | 7.94%         |
| 2015     | 73   | 73   | -0.87%         | -0.72%           | 49.32%  | 36.99%  | 10.96%        | 73   | -7.65%         | -3.35%           | 32.88%  | 31.51%  | 15.07%        |
| 2016     | 69   | 69   | -1.33%         | 0.25%            | 50.72%  | 24.64%  | 4.35%         | 69   | -5.98%         | -3.95%           | 40.58%  | 31.88%  | 8.70%         |
| 2017     | 47   | 47   | -4.48%         | -7.22%           | 44.68%  | 40.43%  | 2.13%         | 47   | -9.53%         | -9.59%           | 31.91%  | 42.55%  | 6.38%         |
| 2018     | 56   | 56   | -4.92%         | -5.92%           | 41.07%  | 53.57%  | 1.79%         | 56   | -1.94%         | -4.11%           | 32.14%  | 23.21%  | 7.14%         |
| 2019     | 70   | 70   | 2.13%          | -10.67%          | 40.00%  | 48.57%  | 0.00%         | 70   | -4.65%         | -7.18%           | 31.43%  | 25.71%  | 4.29%         |
| 2020     | 82   | 82   | 7.39%          | -2.31%           | 46.34%  | 13.41%  | 1.22%         | 82   | -12.60%        | -8.07%           | 31.71%  | 42.68%  | 8.54%         |
| 2021     | 100  | 100  | -9.21%         | -11.88%          | 37.00%  | 56.00%  | 0.00%         | 100  | -14.65%        | -11.89%          | 22.00%  | 54.00%  | 3.00%         |
| 2022     | 78   | 78   | -8.50%         | -11.11%          | 41.03%  | 66.67%  | 2.56%         | 78   | -16.24%        | -15.05%          | 17.95%  | 52.56%  | 5.13%         |
| 2023     | 44   | 44   | -15.93%        | -18.99%          | 34.09%  | 40.91%  | 0.00%         | 35   | -11.70%        | -19.29%          | 25.71%  | 40.00%  | 5.71%         |
| 2024     | 48   | 48   | 10.78%         | -10.74%          | 41.67%  | 31.25%  | 0.00%         | 0    | —              | —                | —       | —       | —             |
| 2025     | 45   | 31   | -10.42%        | -6.36%           | 38.71%  | 38.71%  | 0.00%         | 0    | —              | —                | —       | —       | —             |
| 2026     | 57   | 0    | —              | —                | —       | —       | —             | 0    | —              | —                | —       | —       | —             |
| all buys | 1856 | 1785 | 0.66%          | -2.70%           | 45.66%  | 37.59%  | 4.03%         | 1697 | -3.85%         | -2.70%           | 42.43%  | 37.77%  | 9.43%         |

### Against the stocks they were chosen from

The same reading for every candidate of every rebalance (each stock that passed the screens and had a quote), equal-weighted: `candidates_excess` is their mean annualized return minus the benchmark's, `vs_candidates` the buys' mean minus theirs, `*_lost` the shares with a negative return. `peers_excess` is the mean, over the buys, of the candidates of the same rebalance in the same band of `log_marketcap_rank` (20 bands), and `vs_peers` the buys' mean lead over them. **Read `vs_peers` for the selection.** Against a capitalization-weighted benchmark the average small stock trails by a wide margin in every period, so a ranking that only prefers large companies beats `candidates` without choosing well among them; and when `candidates_excess` and `peers_excess` are far below zero, the benchmark outran equal-weighted stocks of every kind and no equal-weighted selection from this universe kept up with it.

Over 3 years:

| year     | buys | buys_excess | candidates_excess | vs_candidates | peers_excess | vs_peers | buys_lost | candidates_lost | peers_lost |
| -------- | ---- | ----------- | ----------------- | ------------- | ------------ | -------- | --------- | --------------- | ---------- |
| 2005     | 470  | 1.35%       | -0.34%            | 1.69%         | 1.27%        | 0.08%    | 37.23%    | 51.06%          | 37.52%     |
| 2006     | 74   | -5.81%      | -0.40%            | -5.41%        | -2.48%       | -3.33%   | 75.68%    | 71.71%          | 75.87%     |
| 2007     | 72   | -1.37%      | 1.00%             | -2.37%        | -0.18%       | -1.19%   | 70.83%    | 63.76%          | 66.94%     |
| 2008     | 79   | -0.14%      | 2.24%             | -2.37%        | 2.82%        | -2.95%   | 45.57%    | 34.33%          | 37.05%     |
| 2009     | 105  | 2.95%       | 1.59%             | 1.36%         | 4.52%        | -1.57%   | 16.19%    | 12.08%          | 12.29%     |
| 2010     | 59   | -2.17%      | -0.65%            | -1.51%        | 0.15%        | -2.32%   | 15.25%    | 13.06%          | 13.00%     |
| 2011     | 59   | -1.41%      | -1.00%            | -0.41%        | -1.03%       | -0.38%   | 10.17%    | 11.95%          | 12.57%     |
| 2012     | 56   | -4.10%      | -1.50%            | -2.60%        | -1.20%       | -2.90%   | 23.21%    | 14.02%          | 13.67%     |
| 2013     | 50   | -0.83%      | -2.91%            | 2.08%         | -3.75%       | 2.93%    | 26.00%    | 23.67%          | 25.38%     |
| 2014     | 63   | -6.91%      | -4.27%            | -2.64%        | -5.16%       | -1.75%   | 39.68%    | 28.31%          | 34.31%     |
| 2015     | 73   | -7.65%      | -4.05%            | -3.59%        | -5.02%       | -2.63%   | 31.51%    | 25.35%          | 28.30%     |
| 2016     | 69   | -5.98%      | -2.82%            | -3.17%        | -3.78%       | -2.20%   | 31.88%    | 21.17%          | 24.45%     |
| 2017     | 47   | -9.53%      | -4.33%            | -5.20%        | -5.63%       | -3.90%   | 42.55%    | 30.99%          | 35.32%     |
| 2018     | 56   | -1.94%      | -3.61%            | 1.68%         | -4.77%       | 2.84%    | 23.21%    | 17.53%          | 19.72%     |
| 2019     | 70   | -4.65%      | -2.86%            | -1.78%        | -3.65%       | -1.00%   | 25.71%    | 17.82%          | 19.35%     |
| 2020     | 82   | -12.60%     | -2.60%            | -10.01%       | -3.19%       | -9.41%   | 42.68%    | 24.33%          | 27.74%     |
| 2021     | 100  | -14.65%     | -7.61%            | -7.04%        | -9.18%       | -5.46%   | 54.00%    | 38.64%          | 42.65%     |
| 2022     | 78   | -16.24%     | -8.72%            | -7.52%        | -10.37%      | -5.87%   | 52.56%    | 34.81%          | 43.84%     |
| 2023     | 35   | -11.70%     | -10.30%           | -1.40%        | -12.66%      | 0.96%    | 40.00%    | 28.85%          | 32.41%     |
| all buys | 1697 | -3.85%      | -2.73%            | -1.12%        | -1.99%       | -1.86%   | 37.77%    | 29.97%          | 33.56%     |

Over 1 year:

| year     | buys | buys_excess | candidates_excess | vs_candidates | peers_excess | vs_peers | buys_lost | candidates_lost | peers_lost |
| -------- | ---- | ----------- | ----------------- | ------------- | ------------ | -------- | --------- | --------------- | ---------- |
| 2005     | 470  | 4.08%       | 1.00%             | 3.08%         | 4.19%        | -0.11%   | 31.06%    | 32.04%          | 30.90%     |
| 2006     | 74   | 1.84%       | 2.59%             | -0.75%        | 2.84%        | -1.01%   | 29.73%    | 23.32%          | 23.78%     |
| 2007     | 72   | 4.61%       | 2.88%             | 1.73%         | 0.52%        | 4.09%    | 65.28%    | 66.41%          | 69.58%     |
| 2008     | 79   | -9.77%      | 3.50%             | -13.27%       | 0.12%        | -9.89%   | 88.61%    | 76.38%          | 81.28%     |
| 2009     | 105  | 7.96%       | 8.36%             | -0.40%        | 14.32%       | -6.36%   | 12.38%    | 14.80%          | 12.40%     |
| 2010     | 59   | 16.00%      | 4.28%             | 11.72%        | 6.16%        | 9.84%    | 15.25%    | 20.91%          | 24.45%     |
| 2011     | 59   | -0.99%      | -2.05%            | 1.05%         | -2.33%       | 1.33%    | 37.29%    | 34.87%          | 37.66%     |
| 2012     | 56   | -3.04%      | 1.31%             | -4.35%        | 2.54%        | -5.58%   | 28.57%    | 16.17%          | 17.68%     |
| 2013     | 50   | 5.61%       | 1.56%             | 4.05%         | 1.33%        | 4.29%    | 14.00%    | 14.33%          | 16.63%     |
| 2014     | 63   | -4.57%      | -1.97%            | -2.61%        | -2.56%       | -2.02%   | 44.44%    | 35.73%          | 39.66%     |
| 2015     | 73   | -0.87%      | -2.83%            | 1.96%         | -3.31%       | 2.44%    | 36.99%    | 46.85%          | 46.33%     |
| 2016     | 69   | -1.33%      | -1.32%            | -0.00%        | -0.76%       | -0.57%   | 24.64%    | 22.96%          | 27.14%     |
| 2017     | 47   | -4.48%      | -2.30%            | -2.18%        | -3.81%       | -0.67%   | 40.43%    | 30.97%          | 30.05%     |
| 2018     | 56   | -4.92%      | 0.67%             | -5.60%        | -0.35%       | -4.58%   | 53.57%    | 37.35%          | 40.49%     |
| 2019     | 70   | 2.13%       | -2.11%            | 4.25%         | -3.17%       | 5.30%    | 48.57%    | 39.44%          | 43.41%     |
| 2020     | 82   | 7.39%       | 3.03%             | 4.37%         | 7.64%        | -0.25%   | 13.41%    | 14.13%          | 12.79%     |
| 2021     | 100  | -9.21%      | -3.99%            | -5.22%        | -5.09%       | -4.13%   | 56.00%    | 54.54%          | 47.03%     |
| 2022     | 78   | -8.50%      | -3.00%            | -5.50%        | -2.71%       | -5.80%   | 66.67%    | 49.51%          | 57.33%     |
| 2023     | 44   | -15.93%     | -9.54%            | -6.39%        | -12.81%      | -3.12%   | 40.91%    | 28.41%          | 33.23%     |
| 2024     | 48   | 10.78%      | -5.12%            | 15.91%        | -5.29%       | 16.07%   | 31.25%    | 38.98%          | 39.92%     |
| 2025     | 31   | -10.42%     | -1.27%            | -9.15%        | -4.90%       | -5.51%   | 38.71%    | 36.13%          | 39.89%     |
| all buys | 1785 | 0.66%       | -0.32%            | 0.98%         | 1.25%        | -0.59%   | 37.59%    | 35.55%          | 35.75%     |

## Coverage & diagnostics

- rebalance months: 254; months with **no** qualifying candidate: 0; with fewer than top_k=10000 candidates: 254; with no purchase: 34
- mean stocks in the point-in-time cross-section: 4048.0 (min 3639)
- mean after the per-model min_score floor: 4048.0 (min 3639)
- mean after the column filters: 4048.0 (min 3639)
- mean after the investability filter: 399.5 (min 363)
- mean with a tradable quote: 394.8 (min 360)
- holdings sold because they fell below the selling line (10000): 1436
- turnover: 3% of the portfolio sold a year, mean over the run; cash held: 0.0% of the portfolio, mean over the valuation dates
- forced delisting liquidations: 42 (final-print convention, sell cost applied)

## Assumptions (all of them)

- Execution at the trade date's total-return adjusted close (dividends implicitly reinvested), fractional shares, no market impact beyond the flat per-side cost.
- No taxes on dividends, sales or delistings, for either leg: a book held to the horizon and the benchmark are taxed alike in practice, a selling rule is not (decision 84).
- The benchmark is the bare index: no expense ratio is charged, which flatters it against a fund by roughly its expense ratio compounded over the window.
- Candidates need a print within 3 day(s) of the trade date; positions silent for 30+ days are liquidated at their final print (the upstream delisting convention).
- Signals use each stock's latest completed-quarter median-kind snapshot, at most 200 days old — up to a quarter-plus staler than a live inference run, and ranked within the snapshot's own quarter rather than the trade date's cross-section.
- Trade years inside a bundle's walk-forward folds use that year's fold model (trained purged/embargoed on years before it). Years past the last fold are served by **simulated year-end deployment refits**: the same config refit on every row whose label window was fully observable by Jan 1 of the trade year (+45d settlement lag) — data/manual.md §4 rule 7 applied point-in-time; no split tags are read and no test set exists (see the refit appendix).
- Those later trade years — and all valuation past the last fold — overlap the sealed holdout era. That is what a live simulation requires, but it makes this segment selection-toxic: results there are context; feeding them back into model or strategy selection erodes the holdout.

## Provenance

- backtest configurations tried against dataset `1.5.1`: 84 (this one included; every run is logged, failures too)
- fold definitions: `data/datasets/dataset_v1.5.1/split_folds.parquet` (frozen upstream; the buy window is the intersection of every bundle's fold years)
- model bundles:
- `factor_mom_12_2_3y_v151` — label `fwd_3y_cagr >= 0.0 & fwd_3y_max_drawdown_from_entry < 0.3` (3y), model `rank_factor`, config `5a558bd472f35c81`, train run `14024723ce51`, folds 2005–2020; 2021–2026 served by year-end refits (from `experiments/models/factor_mom_12_2_3y_v151_14024723ce51`)

### Simulated year-end refits

One refit per (bundle, trade year) past that bundle's folds — trained on rows whose labels were observable by Jan 1, all snapshot kinds, delistings included, no split tags read. `source = cache` rows were reused from the refit cache (identical by construction: the cache key pins train config, dataset version, year, and label lag):

| bundle                  | trade_year | n_train_rows | effective_train_size | last_usable_snapshot | source |
| ----------------------- | ---------- | ------------ | -------------------- | -------------------- | ------ |
| factor_mom_12_2_3y_v151 | 2021       | 1105684      | 38493.8000           | 2017-11-17           | cache  |
| factor_mom_12_2_3y_v151 | 2022       | 1149454      | 39914.7000           | 2018-11-16           | cache  |
| factor_mom_12_2_3y_v151 | 2023       | 1193792      | 41336                | 2019-11-15           | cache  |
| factor_mom_12_2_3y_v151 | 2024       | 1238172      | 42767.3000           | 2020-11-17           | cache  |
| factor_mom_12_2_3y_v151 | 2025       | 1289260      | 44618.4000           | 2021-11-17           | cache  |
| factor_mom_12_2_3y_v151 | 2026       | 1344427      | 46562.4000           | 2022-11-17           | cache  |

### Artifacts

- equity_curve: `reports/backtest/bt89_e1_lc90_mcap_all_from200507_4f54cc3ef67eb2cb_equity.csv`
- trades: `reports/backtest/bt89_e1_lc90_mcap_all_from200507_4f54cc3ef67eb2cb_trades.csv`
- rebalances: `reports/backtest/bt89_e1_lc90_mcap_all_from200507_4f54cc3ef67eb2cb_rebalances.csv`
- equity_plot: `reports/backtest/bt89_e1_lc90_mcap_all_from200507_4f54cc3ef67eb2cb_equity.png`
