# Portfolio backtest — bt89_forest_n10_l10

- run `7601e04fdc17`, git `d730489ca77ced32fe1c9f823c6f5409a3323bb0`, backtest config `ddcbab3b66190c41`
- dataset `1.5.1` (sha256 `225174868902e363fa8e78a42edfd661fb67fdaaac0fa5b03d073524d2776682`), price panel `prices_v1.0` (benchmark `SPY`)
- buy window: 2005–2026 (last buy 2026-08-21), valuation through 2026-08-21; trade years past a bundle's walk-forward folds are served by `model_update = "refit"` (see the bundle list below)
- both legs start with 10,000.00 on the first trading day and receive nothing more; the strategy trades on the first trading day of each month, the benchmark is bought once, in fractional shares, and held

**These are simulated, cost-adjusted paper results under the assumptions below — not live performance.** Scores come from walk-forward fold models (each trade year scored by a model trained, purged and embargoed, on years before it); deployment bundles are never backtested.

## Headline

| leg       | initial_cash | final_value | cagr   | max_drawdown | costs_paid |
| --------- | ------------ | ----------- | ------ | ------------ | ---------- |
| strategy  | 10,000.00    | 56,019.88   | 8.29%  | -35.43%      | 9,484.73   |
| benchmark | 10,000.00    | 94,388.84   | 10.94% | -52.91%      | 0.00       |

`cagr` is the annual growth of the starting sum into the final value, the metric of record. Not comparable with reports written before decision 87, whose legs received monthly deposits and whose `cagr` was money-weighted.

## By period

| period                | cagr  | benchmark_cagr | drawdown | benchmark_drawdown |
| --------------------- | ----- | -------------- | -------- | ------------------ |
| whole run             | 8.29% | 10.94%         | -35.43%  | -52.91%            |
| through 2020 (judged) | 8.24% | 9.41%          | -35.43%  | -52.91%            |
| from 2021 (context)   | 8.44% | 15.38%         | -17.82%  | -22.37%            |

One continuous run, split at the first valuation of 2021. A portfolio is judged on the years through 2020; the later years are context (decision 85.1).

## Per-year results (era slice)

| year              | strategy | benchmark | excess  | n_buys | mean_pick_score |
| ----------------- | -------- | --------- | ------- | ------ | --------------- |
| 2005              | 5.65%    | 7.18%     | -1.53%  | 29     | -39.1379        |
| 2006              | 18.09%   | 13.64%    | 4.45%   | 20     | -35.3000        |
| 2007              | -1.54%   | 4.40%     | -5.94%  | 17     | -28.4118        |
| 2008 (GFC)        | -18.90%  | -34.33%   | 15.43%  | 15     | -17.2667        |
| 2009 (GFC)        | 22.06%   | 24.75%    | -2.69%  | 24     | -20.5000        |
| 2010              | 21.90%   | 14.31%    | 7.59%   | 20     | -13.6500        |
| 2011              | 10.92%   | 2.45%     | 8.47%   | 26     | -16.4231        |
| 2012              | 8.69%    | 17.10%    | -8.41%  | 27     | -20.4815        |
| 2013              | 15.30%   | 27.76%    | -12.47% | 29     | -12.7931        |
| 2014              | 11.47%   | 14.50%    | -3.03%  | 26     | -9.6923         |
| 2015              | 1.85%    | -0.11%    | 1.96%   | 26     | -9.4615         |
| 2016              | 12.26%   | 14.46%    | -2.20%  | 24     | -15             |
| 2017              | 19.32%   | 21.64%    | -2.32%  | 26     | -10.8846        |
| 2018              | 2.22%    | -5.14%    | 7.36%   | 27     | -18.7037        |
| 2019              | 21.83%   | 32.31%    | -10.48% | 17     | -15.5882        |
| 2020 (COVID)      | -9.00%   | 15.68%    | -24.68% | 25     | -12.7200        |
| 2021              | 32.99%   | 31.28%    | 1.71%   | 18     | -9.2222         |
| 2022 (rate-shock) | -9.79%   | -18.99%   | 9.19%   | 28     | -10.6429        |
| 2023              | 1.48%    | 26.01%    | -24.54% | 30     | -8.7667         |
| 2024              | 9.17%    | 25.28%    | -16.11% | 21     | -7.6667         |
| 2025              | 10.79%   | 18.22%    | -7.44%  | 21     | -9.5238         |
| 2026              | 7.16%    | 12.68%    | -5.52%  | 17     | -9.0588         |

**Defensive hypothesis:** Benchmark down-years in window: 4; strategy lost less (positive excess) in 4 of them. See the tagged rows above — few, correlated observations, wide uncertainty.

## Strategy definition

- signal: 1 walk-forward model(s), combined by `mean_rank`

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
| Utilities              | 103  | 20.08% |
| Real Estate            | 69   | 13.45% |
| Consumer Defensive     | 69   | 13.45% |
| Industrials            | 65   | 12.67% |
| Healthcare             | 43   | 8.38%  |
| Energy                 | 40   | 7.80%  |
| Consumer Cyclical      | 38   | 7.41%  |
| Financial Services     | 29   | 5.65%  |
| Technology             | 25   | 4.87%  |
| Communication Services | 21   | 4.09%  |
| Basic Materials        | 11   | 2.14%  |

| year | buys | stocks | groups | largest_group      | largest_share |
| ---- | ---- | ------ | ------ | ------------------ | ------------- |
| 2005 | 29   | 25     | 9      | Real Estate        | 27.59%        |
| 2006 | 20   | 17     | 6      | Financial Services | 35.00%        |
| 2007 | 17   | 16     | 9      | Real Estate        | 23.53%        |
| 2008 | 15   | 15     | 6      | Utilities          | 40.00%        |
| 2009 | 24   | 22     | 6      | Utilities          | 25.00%        |
| 2010 | 20   | 20     | 7      | Utilities          | 35.00%        |
| 2011 | 26   | 25     | 8      | Utilities          | 23.08%        |
| 2012 | 27   | 25     | 8      | Energy             | 25.93%        |
| 2013 | 29   | 25     | 9      | Utilities          | 20.69%        |
| 2014 | 26   | 24     | 8      | Industrials        | 26.92%        |
| 2015 | 26   | 26     | 8      | Consumer Defensive | 23.08%        |
| 2016 | 24   | 24     | 9      | Real Estate        | 29.17%        |
| 2017 | 26   | 24     | 8      | Utilities          | 23.08%        |
| 2018 | 27   | 24     | 9      | Utilities          | 22.22%        |
| 2019 | 17   | 15     | 7      | Utilities          | 41.18%        |
| 2020 | 25   | 24     | 9      | Utilities          | 24.00%        |
| 2021 | 18   | 17     | 7      | Real Estate        | 33.33%        |
| 2022 | 28   | 28     | 7      | Consumer Defensive | 25.00%        |
| 2023 | 30   | 26     | 7      | Industrials        | 23.33%        |
| 2024 | 21   | 18     | 8      | Consumer Defensive | 28.57%        |
| 2025 | 21   | 18     | 9      | Utilities          | 19.05%        |
| 2026 | 17   | 17     | 8      | Utilities          | 17.65%        |

## What the buys went on to do

Every buy read on its own, over the 1, 3 years after its trade date, from the price panel: `mean_excess` and `median_excess` are the buys' annualized return minus the benchmark's over the same dates, `beat` the share above it, `lost` the share with a negative return, `early_exit` the share that stopped printing before the horizon (they exit at the final print and the proceeds ride the benchmark to the horizon, as a portfolio reinvests what an acquisition pays out). `n` counts the buys whose horizon ends inside the valuation window. One buy that opened a position, one vote, no costs, and read to the horizon whether or not the portfolio held it that long: this reads the selection, where the headline reads the portfolio.

| year     | buys | n_1y | mean_excess_1y | median_excess_1y | beat_1y | lost_1y | early_exit_1y | n_3y | mean_excess_3y | median_excess_3y | beat_3y | lost_3y | early_exit_3y |
| -------- | ---- | ---- | -------------- | ---------------- | ------- | ------- | ------------- | ---- | -------------- | ---------------- | ------- | ------- | ------------- |
| 2005     | 29   | 29   | 3.66%          | -5.07%           | 44.83%  | 34.48%  | 0.00%         | 29   | -2.08%         | 0.32%            | 51.72%  | 34.48%  | 17.24%        |
| 2006     | 20   | 20   | 7.22%          | 1.87%            | 60.00%  | 5.00%   | 35.00%        | 20   | 0.88%          | -0.39%           | 45.00%  | 80.00%  | 45.00%        |
| 2007     | 17   | 17   | -3.34%         | 8.09%            | 52.94%  | 76.47%  | 5.88%         | 17   | 3.03%          | 7.43%            | 58.82%  | 47.06%  | 5.88%         |
| 2008     | 15   | 15   | 9.53%          | 8.33%            | 80.00%  | 80.00%  | 0.00%         | 15   | 4.40%          | 7.80%            | 66.67%  | 26.67%  | 13.33%        |
| 2009     | 24   | 24   | 3.21%          | 1.48%            | 54.17%  | 4.17%   | 4.17%         | 24   | 6.14%          | 4.79%            | 79.17%  | 0.00%   | 4.17%         |
| 2010     | 20   | 20   | 7.40%          | 5.03%            | 80.00%  | 5.00%   | 0.00%         | 20   | 1.73%          | 0.81%            | 55.00%  | 5.00%   | 0.00%         |
| 2011     | 26   | 26   | 1.36%          | 2.66%            | 57.69%  | 23.08%  | 0.00%         | 26   | -4.28%         | -4.98%           | 26.92%  | 7.69%   | 0.00%         |
| 2012     | 27   | 27   | 1.39%          | -0.45%           | 48.15%  | 14.81%  | 0.00%         | 27   | -2.53%         | -1.48%           | 37.04%  | 3.70%   | 0.00%         |
| 2013     | 29   | 29   | -8.15%         | -12.57%          | 34.48%  | 13.79%  | 3.45%         | 29   | 2.20%          | 1.42%            | 62.07%  | 0.00%   | 10.34%        |
| 2014     | 26   | 26   | 3.78%          | 6.22%            | 65.38%  | 19.23%  | 0.00%         | 26   | 2.55%          | 3.28%            | 65.38%  | 7.69%   | 7.69%         |
| 2015     | 26   | 26   | 5.46%          | 4.29%            | 73.08%  | 19.23%  | 7.69%         | 26   | -1.08%         | 0.04%            | 50.00%  | 11.54%  | 7.69%         |
| 2016     | 24   | 24   | -3.79%         | -5.67%           | 37.50%  | 20.83%  | 0.00%         | 24   | -1.52%         | -0.12%           | 50.00%  | 16.67%  | 0.00%         |
| 2017     | 26   | 26   | -5.92%         | -9.00%           | 34.62%  | 30.77%  | 0.00%         | 26   | -1.69%         | -1.22%           | 46.15%  | 23.08%  | 3.85%         |
| 2018     | 27   | 27   | 11.42%         | 10.22%           | 81.48%  | 7.41%   | 14.81%        | 27   | -2.04%         | -0.14%           | 48.15%  | 7.41%   | 14.81%        |
| 2019     | 17   | 17   | -18.68%        | -15.28%          | 11.76%  | 58.82%  | 0.00%         | 17   | -10.18%        | -11.31%          | 0.00%   | 35.29%  | 0.00%         |
| 2020     | 25   | 25   | -20.15%        | -23.66%          | 8.00%   | 24.00%  | 4.00%         | 25   | -4.93%         | -3.66%           | 32.00%  | 16.00%  | 8.00%         |
| 2021     | 18   | 18   | 4.54%          | 13.35%           | 66.67%  | 44.44%  | 0.00%         | 18   | -5.87%         | -6.04%           | 22.22%  | 27.78%  | 0.00%         |
| 2022     | 28   | 28   | -6.34%         | -5.44%           | 35.71%  | 64.29%  | 3.57%         | 28   | -9.20%         | -10.21%          | 17.86%  | 25.00%  | 3.57%         |
| 2023     | 30   | 30   | -17.85%        | -19.19%          | 20.00%  | 33.33%  | 0.00%         | 21   | -12.81%        | -11.61%          | 4.76%   | 23.81%  | 0.00%         |
| 2024     | 21   | 21   | -0.49%         | -2.13%           | 47.62%  | 23.81%  | 0.00%         | 0    | —              | —                | —       | —       | —             |
| 2025     | 21   | 16   | -10.44%        | -7.47%           | 25.00%  | 25.00%  | 6.25%         | 0    | —              | —                | —       | —       | —             |
| 2026     | 17   | 0    | —              | —                | —       | —       | —             | 0    | —              | —                | —       | —       | —             |
| all buys | 513  | 491  | -1.89%         | -2.13%           | 47.86%  | 28.11%  | 3.87%         | 445  | -1.99%         | -1.38%           | 43.60%  | 19.33%  | 7.42%         |

### Against the stocks they were chosen from

The same reading for every candidate of every rebalance (each stock that passed the screens and had a quote), equal-weighted: `candidates_excess` is their mean annualized return minus the benchmark's, `vs_candidates` the buys' mean minus theirs, `*_lost` the shares with a negative return. `peers_excess` is the mean, over the buys, of the candidates of the same rebalance in the same band of `log_marketcap_rank` (20 bands), and `vs_peers` the buys' mean lead over them. **Read `vs_peers` for the selection.** Against a capitalization-weighted benchmark the average small stock trails by a wide margin in every period, so a ranking that only prefers large companies beats `candidates` without choosing well among them; and when `candidates_excess` and `peers_excess` are far below zero, the benchmark outran equal-weighted stocks of every kind and no equal-weighted selection from this universe kept up with it.

Over 3 years:

| year     | buys | buys_excess | candidates_excess | vs_candidates | peers_excess | vs_peers | buys_lost | candidates_lost | peers_lost |
| -------- | ---- | ----------- | ----------------- | ------------- | ------------ | -------- | --------- | --------------- | ---------- |
| 2005     | 29   | -2.08%      | -7.65%            | 5.57%         | -2.60%       | 0.51%    | 34.48%    | 51.93%          | 42.22%     |
| 2006     | 20   | 0.88%       | -9.20%            | 10.08%        | -3.28%       | 4.17%    | 80.00%    | 77.47%          | 73.01%     |
| 2007     | 17   | 3.03%       | -6.61%            | 9.64%         | -0.43%       | 3.47%    | 47.06%    | 69.62%          | 65.19%     |
| 2008     | 15   | 4.40%       | -1.41%            | 5.81%         | -0.38%       | 4.78%    | 26.67%    | 42.57%          | 42.79%     |
| 2009     | 24   | 6.14%       | -0.01%            | 6.15%         | 2.37%        | 3.77%    | 0.00%     | 24.96%          | 13.72%     |
| 2010     | 20   | 1.73%       | -5.91%            | 7.64%         | -1.00%       | 2.73%    | 5.00%     | 27.42%          | 15.77%     |
| 2011     | 26   | -4.28%      | -7.68%            | 3.40%         | -1.90%       | -2.38%   | 7.69%     | 27.47%          | 13.62%     |
| 2012     | 27   | -2.53%      | -7.07%            | 4.54%         | -2.27%       | -0.27%   | 3.70%     | 27.79%          | 16.67%     |
| 2013     | 29   | 2.20%       | -10.38%           | 12.59%        | -3.97%       | 6.17%    | 0.00%     | 39.52%          | 24.61%     |
| 2014     | 26   | 2.55%       | -11.40%           | 13.95%        | -3.67%       | 6.22%    | 7.69%     | 41.08%          | 26.71%     |
| 2015     | 26   | -1.08%      | -10.39%           | 9.31%         | -4.39%       | 3.31%    | 11.54%    | 37.61%          | 25.41%     |
| 2016     | 24   | -1.52%      | -9.18%            | 7.66%         | -3.47%       | 1.96%    | 16.67%    | 35.01%          | 24.36%     |
| 2017     | 26   | -1.69%      | -14.54%           | 12.84%        | -5.20%       | 3.50%    | 23.08%    | 50.60%          | 34.61%     |
| 2018     | 27   | -2.04%      | -11.65%           | 9.60%         | -4.59%       | 2.55%    | 7.41%     | 36.68%          | 22.21%     |
| 2019     | 17   | -10.18%     | -11.93%           | 1.75%         | -5.75%       | -4.43%   | 35.29%    | 39.82%          | 27.38%     |
| 2020     | 25   | -4.93%      | -8.77%            | 3.84%         | -3.12%       | -1.81%   | 16.00%    | 39.44%          | 27.71%     |
| 2021     | 18   | -5.87%      | -21.47%           | 15.60%        | -8.91%       | 3.04%    | 27.78%    | 56.31%          | 39.37%     |
| 2022     | 28   | -9.20%      | -22.27%           | 13.07%        | -7.96%       | -1.24%   | 25.00%    | 52.54%          | 35.20%     |
| 2023     | 21   | -12.81%     | -21.29%           | 8.48%         | -9.21%       | -3.60%   | 23.81%    | 46.03%          | 26.95%     |
| all buys | 445  | -1.99%      | -10.29%           | 8.30%         | -3.70%       | 1.71%    | 19.33%    | 44.04%          | 30.24%     |

Over 1 year:

| year     | buys | buys_excess | candidates_excess | vs_candidates | peers_excess | vs_peers | buys_lost | candidates_lost | peers_lost |
| -------- | ---- | ----------- | ----------------- | ------------- | ------------ | -------- | --------- | --------------- | ---------- |
| 2005     | 29   | 3.66%       | 5.25%             | -1.59%        | 3.81%        | -0.15%   | 34.48%    | 38.73%          | 34.31%     |
| 2006     | 20   | 7.22%       | -0.15%            | 7.37%         | 2.00%        | 5.22%    | 5.00%     | 38.08%          | 26.21%     |
| 2007     | 17   | -3.34%      | -7.00%            | 3.66%         | 0.60%        | -3.94%   | 76.47%    | 73.36%          | 65.85%     |
| 2008     | 15   | 9.53%       | 4.28%             | 5.26%         | -0.61%       | 10.15%   | 80.00%    | 73.80%          | 82.03%     |
| 2009     | 24   | 3.21%       | 31.66%            | -28.45%       | 13.92%       | -10.71%  | 4.17%     | 23.03%          | 16.06%     |
| 2010     | 20   | 7.40%       | 5.09%             | 2.31%         | 7.78%        | -0.38%   | 5.00%     | 33.28%          | 22.71%     |
| 2011     | 26   | 1.36%       | -7.55%            | 8.91%         | -3.13%       | 4.49%    | 23.08%    | 48.29%          | 36.39%     |
| 2012     | 27   | 1.39%       | 3.72%             | -2.33%        | 3.26%        | -1.88%   | 14.81%    | 27.49%          | 19.34%     |
| 2013     | 29   | -8.15%      | 1.72%             | -9.87%        | 1.88%        | -10.03%  | 13.79%    | 28.73%          | 14.38%     |
| 2014     | 26   | 3.78%       | -7.02%            | 10.79%        | -0.43%       | 4.21%    | 19.23%    | 47.37%          | 33.59%     |
| 2015     | 26   | 5.46%       | -9.45%            | 14.90%        | -3.57%       | 9.02%    | 19.23%    | 56.17%          | 44.34%     |
| 2016     | 24   | -3.79%      | 2.15%             | -5.93%        | -0.90%       | -2.89%   | 20.83%    | 30.43%          | 24.18%     |
| 2017     | 26   | -5.92%      | -1.39%            | -4.53%        | -1.14%       | -4.78%   | 30.77%    | 40.54%          | 28.80%     |
| 2018     | 27   | 11.42%      | -9.90%            | 21.33%        | -1.72%       | 13.14%   | 7.41%     | 53.76%          | 44.75%     |
| 2019     | 17   | -18.68%     | -9.73%            | -8.95%        | -7.55%       | -11.14%  | 58.82%    | 55.97%          | 50.35%     |
| 2020     | 25   | -20.15%     | 33.15%            | -53.30%       | 10.17%       | -30.32%  | 24.00%    | 22.31%          | 16.07%     |
| 2021     | 18   | 4.54%       | -16.35%           | 20.89%        | -7.52%       | 12.07%   | 44.44%    | 66.45%          | 54.76%     |
| 2022     | 28   | -6.34%      | -11.56%           | 5.22%         | -1.15%       | -5.19%   | 64.29%    | 58.37%          | 50.29%     |
| 2023     | 30   | -17.85%     | -17.92%           | 0.07%         | -7.33%       | -10.52%  | 33.33%    | 46.09%          | 25.64%     |
| 2024     | 21   | -0.49%      | -10.68%           | 10.19%        | -3.45%       | 2.95%    | 23.81%    | 53.22%          | 37.34%     |
| 2025     | 16   | -10.44%     | 10.29%            | -20.73%       | -0.53%       | -9.91%   | 25.00%    | 40.92%          | 37.26%     |
| all buys | 491  | -1.89%      | -0.84%            | -1.05%        | 0.32%        | -2.21%   | 28.11%    | 46.04%          | 34.54%     |

## Coverage & diagnostics

- rebalance months: 260; months with **no** qualifying candidate: 0; with fewer than top_k=10 candidates: 0; with no purchase: 58
- mean stocks in the point-in-time cross-section: 4063.3 (min 3639)
- mean after the per-model min_score floor: 4063.3 (min 3639)
- mean after the column filters: 4063.3 (min 3639)
- mean after the investability filter: 3244.4 (min 2912)
- mean with a tradable quote: 3164.5 (min 2860)
- holdings sold because they fell below the selling line (10): 503
- turnover: 231% of the portfolio sold a year, mean over the run; cash held: 0.0% of the portfolio, mean over the valuation dates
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

- backtest configurations tried against dataset `1.5.1`: 12 (this one included; every run is logged, failures too)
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

- equity_curve: `reports/backtest/bt89_forest_n10_l10_ddcbab3b66190c41_equity.csv`
- trades: `reports/backtest/bt89_forest_n10_l10_ddcbab3b66190c41_trades.csv`
- rebalances: `reports/backtest/bt89_forest_n10_l10_ddcbab3b66190c41_rebalances.csv`
- equity_plot: `reports/backtest/bt89_forest_n10_l10_ddcbab3b66190c41_equity.png`
