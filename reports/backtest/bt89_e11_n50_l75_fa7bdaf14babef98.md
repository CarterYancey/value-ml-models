# Portfolio backtest — bt89_e11_n50_l75

- run `b95611119f91`, git `d730489ca77ced32fe1c9f823c6f5409a3323bb0`, backtest config `fa7bdaf14babef98`
- dataset `1.5.1` (sha256 `225174868902e363fa8e78a42edfd661fb67fdaaac0fa5b03d073524d2776682`), price panel `prices_v1.0` (benchmark `SPY`)
- buy window: 2005–2026 (last buy 2026-08-21), valuation through 2026-08-21; trade years past a bundle's walk-forward folds are served by `model_update = "refit"` (see the bundle list below)
- both legs start with 10,000.00 on the first trading day and receive nothing more; the strategy trades on the first trading day of each month, the benchmark is bought once, in fractional shares, and held

**These are simulated, cost-adjusted paper results under the assumptions below — not live performance.** Scores come from walk-forward fold models (each trade year scored by a model trained, purged and embargoed, on years before it); deployment bundles are never backtested.

## Headline

| leg       | initial_cash | final_value | cagr   | max_drawdown | costs_paid |
| --------- | ------------ | ----------- | ------ | ------------ | ---------- |
| strategy  | 10,000.00    | 94,007.33   | 10.92% | -36.28%      | 4,415.02   |
| benchmark | 10,000.00    | 94,388.84   | 10.94% | -52.91%      | 0.00       |

`cagr` is the annual growth of the starting sum into the final value, the metric of record. Not comparable with reports written before decision 87, whose legs received monthly deposits and whose `cagr` was money-weighted.

## By period

| period                | cagr   | benchmark_cagr | drawdown | benchmark_drawdown |
| --------------------- | ------ | -------------- | -------- | ------------------ |
| whole run             | 10.92% | 10.94%         | -36.28%  | -52.91%            |
| through 2020 (judged) | 11.08% | 9.41%          | -36.28%  | -52.91%            |
| from 2021 (context)   | 10.44% | 15.38%         | -15.11%  | -22.37%            |

One continuous run, split at the first valuation of 2021. A portfolio is judged on the years through 2020; the later years are context (decision 85.1).

## Per-year results (era slice)

| year              | strategy | benchmark | excess  | n_buys | mean_pick_score |
| ----------------- | -------- | --------- | ------- | ------ | --------------- |
| 2005              | 13.30%   | 7.18%     | 6.13%   | 85     | -56.2431        |
| 2006              | 20.53%   | 13.64%    | 6.89%   | 54     | -60.5000        |
| 2007              | 18.69%   | 4.40%     | 14.29%  | 47     | -62.0496        |
| 2008 (GFC)        | -20.34%  | -34.33%   | 13.98%  | 41     | -69.7398        |
| 2009 (GFC)        | 7.74%    | 24.75%    | -17.01% | 35     | -68.1714        |
| 2010              | 11.28%   | 14.31%    | -3.02%  | 38     | -59.3684        |
| 2011              | 14.97%   | 2.45%     | 12.52%  | 40     | -62.7583        |
| 2012              | 13.85%   | 17.10%    | -3.24%  | 51     | -63.1895        |
| 2013              | 17.08%   | 27.76%    | -10.69% | 44     | -48.3788        |
| 2014              | 15.02%   | 14.50%    | 0.52%   | 40     | -46.9083        |
| 2015              | -0.89%   | -0.11%    | -0.78%  | 51     | -46.7843        |
| 2016              | 18.08%   | 14.46%    | 3.62%   | 49     | -38.0816        |
| 2017              | 24.55%   | 21.64%    | 2.91%   | 52     | -40.0128        |
| 2018              | -5.49%   | -5.14%    | -0.35%  | 59     | -36.8475        |
| 2019              | 41.59%   | 32.31%    | 9.28%   | 60     | -39.2722        |
| 2020 (COVID)      | 1.04%    | 15.68%    | -14.64% | 55     | -33.7879        |
| 2021              | 22.95%   | 31.28%    | -8.33%  | 43     | -24.5659        |
| 2022 (rate-shock) | -5.62%   | -18.99%   | 13.37%  | 45     | -40.0074        |
| 2023              | 3.20%    | 26.01%    | -22.81% | 48     | -41.1736        |
| 2024              | 11.20%   | 25.28%    | -14.08% | 50     | -39.4733        |
| 2025              | 12.22%   | 18.22%    | -6.00%  | 43     | -33.5581        |
| 2026              | 16.99%   | 12.68%    | 4.31%   | 35     | -30.1048        |

**Defensive hypothesis:** Benchmark down-years in window: 4; strategy lost less (positive excess) in 2 of them. See the tagged rows above — few, correlated observations, wide uncertainty.

## Strategy definition

- signal: 3 walk-forward model(s), combined by `mean_rank`

- filters (NULL fails any screen):
- `earnings_yield >= 0.05`
- investability filter:
- `dollar_volume_3m_rank >= 0.2`
- `log_marketcap_rank >= 0.9`
- selection: top 50 by combined score, `marketcap`-weighted; strategy `hold_top_k`
- a holding is sold once it is no longer among the month's first 75 candidates (the selling line; 50 places are filled); one that still is, is never sold or trimmed, so weights drift. Cash buys the new picks towards their target weights first, then tops up holdings below theirs
- costs: 35.0 bps per side (benchmark 0.0 bps)

## What was bought, by `sector`

Shares of the number of buys. A portfolio whose buys sit in one group is one bet, however many stocks it holds.

| group                  | buys | share  |
| ---------------------- | ---- | ------ |
| Industrials            | 204  | 19.15% |
| Consumer Defensive     | 168  | 15.77% |
| Healthcare             | 156  | 14.65% |
| Consumer Cyclical      | 134  | 12.58% |
| Technology             | 120  | 11.27% |
| Communication Services | 76   | 7.14%  |
| Utilities              | 71   | 6.67%  |
| Energy                 | 60   | 5.63%  |
| Basic Materials        | 44   | 4.13%  |
| Real Estate            | 18   | 1.69%  |
| Financial Services     | 14   | 1.31%  |

| year | buys | stocks | groups | largest_group      | largest_share |
| ---- | ---- | ------ | ------ | ------------------ | ------------- |
| 2005 | 85   | 81     | 11     | Consumer Cyclical  | 20.00%        |
| 2006 | 54   | 52     | 11     | Industrials        | 35.19%        |
| 2007 | 47   | 45     | 10     | Industrials        | 23.40%        |
| 2008 | 41   | 40     | 7      | Industrials        | 24.39%        |
| 2009 | 35   | 35     | 7      | Consumer Defensive | 31.43%        |
| 2010 | 38   | 37     | 8      | Healthcare         | 23.68%        |
| 2011 | 40   | 38     | 8      | Consumer Defensive | 22.50%        |
| 2012 | 51   | 49     | 9      | Consumer Defensive | 23.53%        |
| 2013 | 44   | 41     | 8      | Healthcare         | 27.27%        |
| 2014 | 40   | 40     | 8      | Consumer Defensive | 25.00%        |
| 2015 | 51   | 51     | 11     | Industrials        | 19.61%        |
| 2016 | 49   | 48     | 11     | Industrials        | 22.45%        |
| 2017 | 52   | 51     | 10     | Industrials        | 23.08%        |
| 2018 | 59   | 57     | 10     | Consumer Defensive | 22.03%        |
| 2019 | 60   | 59     | 10     | Industrials        | 25.00%        |
| 2020 | 55   | 51     | 9      | Healthcare         | 21.82%        |
| 2021 | 43   | 41     | 8      | Healthcare         | 27.91%        |
| 2022 | 45   | 43     | 9      | Technology         | 20.00%        |
| 2023 | 48   | 48     | 9      | Industrials        | 20.83%        |
| 2024 | 50   | 49     | 9      | Energy             | 20.00%        |
| 2025 | 43   | 42     | 11     | Industrials        | 25.58%        |
| 2026 | 35   | 32     | 8      | Consumer Cyclical  | 20.00%        |

## What the buys went on to do

Every buy read on its own, over the 1, 3 years after its trade date, from the price panel: `mean_excess` and `median_excess` are the buys' annualized return minus the benchmark's over the same dates, `beat` the share above it, `lost` the share with a negative return, `early_exit` the share that stopped printing before the horizon (they exit at the final print and the proceeds ride the benchmark to the horizon, as a portfolio reinvests what an acquisition pays out). `n` counts the buys whose horizon ends inside the valuation window. One buy that opened a position, one vote, no costs, and read to the horizon whether or not the portfolio held it that long: this reads the selection, where the headline reads the portfolio.

| year     | buys | n_1y | mean_excess_1y | median_excess_1y | beat_1y | lost_1y | early_exit_1y | n_3y | mean_excess_3y | median_excess_3y | beat_3y | lost_3y | early_exit_3y |
| -------- | ---- | ---- | -------------- | ---------------- | ------- | ------- | ------------- | ---- | -------------- | ---------------- | ------- | ------- | ------------- |
| 2005     | 85   | 85   | 6.64%          | -1.20%           | 48.24%  | 25.88%  | 1.18%         | 85   | 2.13%          | 1.38%            | 57.65%  | 25.88%  | 8.24%         |
| 2006     | 54   | 54   | 0.63%          | -3.54%           | 44.44%  | 11.11%  | 1.85%         | 54   | 4.15%          | 4.85%            | 72.22%  | 74.07%  | 9.26%         |
| 2007     | 47   | 47   | 5.33%          | 3.83%            | 59.57%  | 61.70%  | 0.00%         | 47   | 5.81%          | 7.35%            | 70.21%  | 51.06%  | 2.13%         |
| 2008     | 41   | 41   | 6.56%          | 5.45%            | 63.41%  | 80.49%  | 7.32%         | 41   | 5.04%          | 5.20%            | 63.41%  | 29.27%  | 9.76%         |
| 2009     | 35   | 35   | -6.57%         | -10.27%          | 28.57%  | 17.14%  | 0.00%         | 35   | 1.34%          | 0.04%            | 51.43%  | 5.71%   | 5.71%         |
| 2010     | 38   | 38   | 4.17%          | 4.24%            | 63.16%  | 15.79%  | 0.00%         | 38   | 1.66%          | 2.42%            | 55.26%  | 5.26%   | 0.00%         |
| 2011     | 40   | 40   | 5.51%          | 0.73%            | 52.50%  | 20.00%  | 0.00%         | 40   | 2.46%          | 2.82%            | 67.50%  | 7.50%   | 7.50%         |
| 2012     | 51   | 51   | 6.70%          | 8.49%            | 68.63%  | 13.73%  | 3.92%         | 51   | 1.15%          | 0.80%            | 58.82%  | 11.76%  | 7.84%         |
| 2013     | 44   | 44   | 3.14%          | 2.68%            | 59.09%  | 2.27%   | 0.00%         | 44   | 2.37%          | 2.83%            | 63.64%  | 6.82%   | 6.82%         |
| 2014     | 40   | 40   | -3.21%         | -6.01%           | 40.00%  | 40.00%  | 0.00%         | 40   | -1.08%         | -0.74%           | 47.50%  | 17.50%  | 7.50%         |
| 2015     | 51   | 51   | -7.01%         | -5.50%           | 31.37%  | 60.78%  | 3.92%         | 51   | -3.53%         | -0.70%           | 41.18%  | 15.69%  | 9.80%         |
| 2016     | 49   | 49   | -5.76%         | -4.45%           | 36.73%  | 24.49%  | 0.00%         | 49   | -4.94%         | -4.70%           | 36.73%  | 20.41%  | 4.08%         |
| 2017     | 52   | 52   | -0.49%         | -0.26%           | 50.00%  | 23.08%  | 0.00%         | 52   | -4.38%         | -3.99%           | 40.38%  | 28.85%  | 3.85%         |
| 2018     | 59   | 59   | 0.21%          | -0.38%           | 49.15%  | 47.46%  | 1.69%         | 59   | -3.88%         | -4.96%           | 30.51%  | 15.25%  | 3.39%         |
| 2019     | 60   | 60   | -6.60%         | -9.45%           | 33.33%  | 60.00%  | 1.67%         | 60   | -5.00%         | -5.09%           | 28.33%  | 18.33%  | 5.00%         |
| 2020     | 55   | 55   | 1.22%          | -8.28%           | 45.45%  | 18.18%  | 1.82%         | 55   | -2.66%         | -2.28%           | 47.27%  | 21.82%  | 3.64%         |
| 2021     | 43   | 43   | -3.48%         | -3.49%           | 37.21%  | 53.49%  | 0.00%         | 43   | -5.29%         | -4.36%           | 37.21%  | 34.88%  | 0.00%         |
| 2022     | 45   | 45   | -0.55%         | 0.25%            | 53.33%  | 46.67%  | 0.00%         | 45   | -11.44%        | -10.62%          | 15.56%  | 35.56%  | 0.00%         |
| 2023     | 48   | 48   | -16.07%        | -19.68%          | 25.00%  | 35.42%  | 0.00%         | 38   | -10.19%        | -8.43%           | 28.95%  | 23.68%  | 2.63%         |
| 2024     | 50   | 50   | -6.40%         | -8.96%           | 36.00%  | 38.00%  | 0.00%         | 0    | —              | —                | —       | —       | —             |
| 2025     | 43   | 34   | -7.26%         | -6.19%           | 38.24%  | 29.41%  | 0.00%         | 0    | —              | —                | —       | —       | —             |
| 2026     | 35   | 0    | —              | —                | —       | —       | —             | 0    | —              | —                | —       | —       | —             |
| all buys | 1065 | 1021 | -0.86%         | -2.85%           | 45.84%  | 34.57%  | 1.18%         | 927  | -1.34%         | -0.48%           | 48.00%  | 24.38%  | 5.29%         |

### Against the stocks they were chosen from

The same reading for every candidate of every rebalance (each stock that passed the screens and had a quote), equal-weighted: `candidates_excess` is their mean annualized return minus the benchmark's, `vs_candidates` the buys' mean minus theirs, `*_lost` the shares with a negative return. `peers_excess` is the mean, over the buys, of the candidates of the same rebalance in the same band of `log_marketcap_rank` (20 bands), and `vs_peers` the buys' mean lead over them. **Read `vs_peers` for the selection.** Against a capitalization-weighted benchmark the average small stock trails by a wide margin in every period, so a ranking that only prefers large companies beats `candidates` without choosing well among them; and when `candidates_excess` and `peers_excess` are far below zero, the benchmark outran equal-weighted stocks of every kind and no equal-weighted selection from this universe kept up with it.

Over 3 years:

| year     | buys | buys_excess | candidates_excess | vs_candidates | peers_excess | vs_peers | buys_lost | candidates_lost | peers_lost |
| -------- | ---- | ----------- | ----------------- | ------------- | ------------ | -------- | --------- | --------------- | ---------- |
| 2005     | 85   | 2.13%       | 0.60%             | 1.53%         | 1.02%        | 1.11%    | 25.88%    | 37.87%          | 32.46%     |
| 2006     | 54   | 4.15%       | 1.93%             | 2.22%         | 1.76%        | 2.38%    | 74.07%    | 66.61%          | 68.05%     |
| 2007     | 47   | 5.81%       | 2.42%             | 3.39%         | 2.34%        | 3.46%    | 51.06%    | 60.32%          | 64.00%     |
| 2008     | 41   | 5.04%       | 2.96%             | 2.08%         | 2.49%        | 2.56%    | 29.27%    | 31.34%          | 37.00%     |
| 2009     | 35   | 1.34%       | 1.70%             | -0.36%        | 2.09%        | -0.75%   | 5.71%     | 10.65%          | 10.24%     |
| 2010     | 38   | 1.66%       | -0.48%            | 2.14%         | -0.34%       | 1.99%    | 5.26%     | 11.51%          | 14.08%     |
| 2011     | 40   | 2.46%       | -0.05%            | 2.51%         | 0.12%        | 2.34%    | 7.50%     | 10.17%          | 9.36%      |
| 2012     | 51   | 1.15%       | -1.06%            | 2.21%         | -0.67%       | 1.82%    | 11.76%    | 12.50%          | 12.83%     |
| 2013     | 44   | 2.37%       | -2.43%            | 4.80%         | -2.62%       | 4.99%    | 6.82%     | 22.75%          | 22.20%     |
| 2014     | 40   | -1.08%      | -4.94%            | 3.86%         | -4.44%       | 3.36%    | 17.50%    | 27.27%          | 27.64%     |
| 2015     | 51   | -3.53%      | -2.73%            | -0.80%        | -3.45%       | -0.09%   | 15.69%    | 23.13%          | 25.80%     |
| 2016     | 49   | -4.94%      | -2.58%            | -2.36%        | -2.54%       | -2.41%   | 20.41%    | 18.36%          | 19.07%     |
| 2017     | 52   | -4.38%      | -6.53%            | 2.15%         | -6.56%       | 2.18%    | 28.85%    | 35.80%          | 38.56%     |
| 2018     | 59   | -3.88%      | -5.93%            | 2.06%         | -5.58%       | 1.71%    | 15.25%    | 21.45%          | 21.34%     |
| 2019     | 60   | -5.00%      | -3.06%            | -1.94%        | -4.06%       | -0.95%   | 18.33%    | 17.75%          | 17.95%     |
| 2020     | 55   | -2.66%      | 1.16%             | -3.83%        | 1.06%        | -3.73%   | 21.82%    | 17.34%          | 18.34%     |
| 2021     | 43   | -5.29%      | -4.36%            | -0.93%        | -3.68%       | -1.61%   | 34.88%    | 31.61%          | 28.40%     |
| 2022     | 45   | -11.44%     | -10.02%           | -1.41%        | -8.45%       | -2.98%   | 35.56%    | 33.84%          | 34.83%     |
| 2023     | 38   | -10.19%     | -8.66%            | -1.53%        | -9.05%       | -1.13%   | 23.68%    | 23.22%          | 22.74%     |
| all buys | 927  | -1.34%      | -1.27%            | -0.07%        | -2.06%       | 0.72%    | 24.38%    | 26.67%          | 28.28%     |

Over 1 year:

| year     | buys | buys_excess | candidates_excess | vs_candidates | peers_excess | vs_peers | buys_lost | candidates_lost | peers_lost |
| -------- | ---- | ----------- | ----------------- | ------------- | ------------ | -------- | --------- | --------------- | ---------- |
| 2005     | 85   | 6.64%       | 3.45%             | 3.19%         | 5.66%        | 0.97%    | 25.88%    | 28.11%          | 29.68%     |
| 2006     | 54   | 0.63%       | 3.91%             | -3.28%        | 3.91%        | -3.28%   | 11.11%    | 18.16%          | 15.32%     |
| 2007     | 47   | 5.33%       | 5.93%             | -0.60%        | 7.89%        | -2.57%   | 61.70%    | 61.91%          | 57.10%     |
| 2008     | 41   | 6.56%       | 4.24%             | 2.32%         | 2.89%        | 3.67%    | 80.49%    | 75.13%          | 82.37%     |
| 2009     | 35   | -6.57%      | 6.84%             | -13.41%       | 7.04%        | -13.62%  | 17.14%    | 13.70%          | 13.50%     |
| 2010     | 38   | 4.17%       | 2.89%             | 1.29%         | 3.09%        | 1.08%    | 15.79%    | 20.30%          | 23.34%     |
| 2011     | 40   | 5.51%       | -0.52%            | 6.02%         | -0.50%       | 6.01%    | 20.00%    | 30.73%          | 31.18%     |
| 2012     | 51   | 6.70%       | 2.36%             | 4.35%         | 3.11%        | 3.59%    | 13.73%    | 14.05%          | 14.35%     |
| 2013     | 44   | 3.14%       | 1.42%             | 1.72%         | 0.81%        | 2.34%    | 2.27%     | 11.92%          | 10.41%     |
| 2014     | 40   | -3.21%      | -4.64%            | 1.43%         | -3.23%       | 0.02%    | 40.00%    | 39.04%          | 39.13%     |
| 2015     | 51   | -7.01%      | -3.02%            | -3.98%        | -5.72%       | -1.29%   | 60.78%    | 48.04%          | 52.76%     |
| 2016     | 49   | -5.76%      | 1.20%             | -6.96%        | 1.61%        | -7.37%   | 24.49%    | 19.11%          | 19.52%     |
| 2017     | 52   | -0.49%      | -4.91%            | 4.42%         | -4.95%       | 4.46%    | 23.08%    | 34.71%          | 32.06%     |
| 2018     | 59   | 0.21%       | -1.67%            | 1.88%         | -2.53%       | 2.74%    | 47.46%    | 43.28%          | 45.46%     |
| 2019     | 60   | -6.60%      | -11.57%           | 4.97%         | -11.36%      | 4.76%    | 60.00%    | 49.21%          | 57.68%     |
| 2020     | 55   | 1.22%       | 4.17%             | -2.95%        | 6.81%        | -5.59%   | 18.18%    | 14.68%          | 12.82%     |
| 2021     | 43   | -3.48%      | 4.66%             | -8.14%        | 3.39%        | -6.87%   | 53.49%    | 42.86%          | 38.17%     |
| 2022     | 45   | -0.55%      | -1.85%            | 1.30%         | 2.04%        | -2.59%   | 46.67%    | 43.46%          | 41.98%     |
| 2023     | 48   | -16.07%     | -10.67%           | -5.41%        | -10.80%      | -5.27%   | 35.42%    | 27.78%          | 28.92%     |
| 2024     | 50   | -6.40%      | -9.36%            | 2.96%         | -8.45%       | 2.05%    | 38.00%    | 41.20%          | 41.70%     |
| 2025     | 34   | -7.26%      | 2.98%             | -10.24%       | 0.59%        | -7.84%   | 29.41%    | 24.39%          | 24.81%     |
| all buys | 1021 | -0.86%      | 0.62%             | -1.48%        | -0.02%       | -0.84%   | 34.57%    | 32.83%          | 34.07%     |

## Coverage & diagnostics

- rebalance months: 260; months with **no** qualifying candidate: 0; with fewer than top_k=50 candidates: 0; with no purchase: 51
- mean stocks in the point-in-time cross-section: 4063.3 (min 3639)
- mean after the per-model min_score floor: 4063.3 (min 3639)
- mean after the column filters: 1066.3 (min 456)
- mean after the investability filter: 157.5 (min 58)
- mean with a tradable quote: 156.5 (min 58)
- holdings sold because they fell below the selling line (75): 1012
- turnover: 73% of the portfolio sold a year, mean over the run; cash held: 0.0% of the portfolio, mean over the valuation dates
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

- backtest configurations tried against dataset `1.5.1`: 30 (this one included; every run is logged, failures too)
- fold definitions: `data/datasets/dataset_v1.5.1/split_folds.parquet` (frozen upstream; the buy window is the intersection of every bundle's fold years)
- model bundles:
- `forest_nonloser_dd30_3y_v151` — label `fwd_3y_cagr >= 0.0 & fwd_3y_max_drawdown_from_entry < 0.3` (3y), model `random_forest`, config `18622748bbbb3719`, train run `3ae9c4fdd685`, folds 2005–2020; 2021–2026 served by year-end refits (from `experiments/models/forest_nonloser_dd30_3y_v151_3ae9c4fdd685`)
- `factor_mom_12_2_3y_v151` — label `fwd_3y_cagr >= 0.0 & fwd_3y_max_drawdown_from_entry < 0.3` (3y), model `rank_factor`, config `5a558bd472f35c81`, train run `14024723ce51`, folds 2005–2020; 2021–2026 served by year-end refits (from `experiments/models/factor_mom_12_2_3y_v151_14024723ce51`)
- `factor_roc_greenblatt_3y_v151` — label `fwd_3y_cagr >= 0.0 & fwd_3y_max_drawdown_from_entry < 0.3` (3y), model `rank_factor`, config `ef0ded7417428fd3`, train run `05dc2c455efc`, folds 2005–2020; 2021–2026 served by year-end refits (from `experiments/models/factor_roc_greenblatt_3y_v151_05dc2c455efc`)

### Simulated year-end refits

One refit per (bundle, trade year) past that bundle's folds — trained on rows whose labels were observable by Jan 1, all snapshot kinds, delistings included, no split tags read. `source = cache` rows were reused from the refit cache (identical by construction: the cache key pins train config, dataset version, year, and label lag):

| bundle                        | trade_year | n_train_rows | effective_train_size | last_usable_snapshot | source |
| ----------------------------- | ---------- | ------------ | -------------------- | -------------------- | ------ |
| forest_nonloser_dd30_3y_v151  | 2021       | 1105684      | 38493.8000           | 2017-11-17           | cache  |
| forest_nonloser_dd30_3y_v151  | 2022       | 1149454      | 39914.7000           | 2018-11-16           | cache  |
| forest_nonloser_dd30_3y_v151  | 2023       | 1193792      | 41336                | 2019-11-15           | cache  |
| forest_nonloser_dd30_3y_v151  | 2024       | 1238172      | 42767.3000           | 2020-11-17           | cache  |
| forest_nonloser_dd30_3y_v151  | 2025       | 1289260      | 44618.4000           | 2021-11-17           | cache  |
| forest_nonloser_dd30_3y_v151  | 2026       | 1344427      | 46562.4000           | 2022-11-17           | cache  |
| factor_mom_12_2_3y_v151       | 2021       | 1105684      | 38493.8000           | 2017-11-17           | cache  |
| factor_mom_12_2_3y_v151       | 2022       | 1149454      | 39914.7000           | 2018-11-16           | cache  |
| factor_mom_12_2_3y_v151       | 2023       | 1193792      | 41336                | 2019-11-15           | cache  |
| factor_mom_12_2_3y_v151       | 2024       | 1238172      | 42767.3000           | 2020-11-17           | cache  |
| factor_mom_12_2_3y_v151       | 2025       | 1289260      | 44618.4000           | 2021-11-17           | cache  |
| factor_mom_12_2_3y_v151       | 2026       | 1344427      | 46562.4000           | 2022-11-17           | cache  |
| factor_roc_greenblatt_3y_v151 | 2021       | 1105684      | 38493.8000           | 2017-11-17           | cache  |
| factor_roc_greenblatt_3y_v151 | 2022       | 1149454      | 39914.7000           | 2018-11-16           | cache  |
| factor_roc_greenblatt_3y_v151 | 2023       | 1193792      | 41336                | 2019-11-15           | cache  |
| factor_roc_greenblatt_3y_v151 | 2024       | 1238172      | 42767.3000           | 2020-11-17           | cache  |
| factor_roc_greenblatt_3y_v151 | 2025       | 1289260      | 44618.4000           | 2021-11-17           | cache  |
| factor_roc_greenblatt_3y_v151 | 2026       | 1344427      | 46562.4000           | 2022-11-17           | cache  |

### Artifacts

- equity_curve: `reports/backtest/bt89_e11_n50_l75_fa7bdaf14babef98_equity.csv`
- trades: `reports/backtest/bt89_e11_n50_l75_fa7bdaf14babef98_trades.csv`
- rebalances: `reports/backtest/bt89_e11_n50_l75_fa7bdaf14babef98_rebalances.csv`
- equity_plot: `reports/backtest/bt89_e11_n50_l75_fa7bdaf14babef98_equity.png`
