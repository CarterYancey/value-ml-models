# Portfolio backtest — bt89_c_n10_l30

- run `0cfc63277293`, git `d730489ca77ced32fe1c9f823c6f5409a3323bb0`, backtest config `fbf87cb3b7d246ec`
- dataset `1.5.1` (sha256 `225174868902e363fa8e78a42edfd661fb67fdaaac0fa5b03d073524d2776682`), price panel `prices_v1.0` (benchmark `SPY`)
- buy window: 2005–2026 (last buy 2026-08-21), valuation through 2026-08-21; trade years past a bundle's walk-forward folds are served by `model_update = "refit"` (see the bundle list below)
- both legs start with 10,000.00 on the first trading day and receive nothing more; the strategy trades on the first trading day of each month, the benchmark is bought once, in fractional shares, and held

**These are simulated, cost-adjusted paper results under the assumptions below — not live performance.** Scores come from walk-forward fold models (each trade year scored by a model trained, purged and embargoed, on years before it); deployment bundles are never backtested.

## Headline

| leg       | initial_cash | final_value | cagr   | max_drawdown | costs_paid |
| --------- | ------------ | ----------- | ------ | ------------ | ---------- |
| strategy  | 10,000.00    | 38,852.45   | 6.48%  | -53.38%      | 5,492.71   |
| benchmark | 10,000.00    | 94,388.84   | 10.94% | -52.91%      | 0.00       |

`cagr` is the annual growth of the starting sum into the final value, the metric of record. Not comparable with reports written before decision 87, whose legs received monthly deposits and whose `cagr` was money-weighted.

## By period

| period                | cagr  | benchmark_cagr | drawdown | benchmark_drawdown |
| --------------------- | ----- | -------------- | -------- | ------------------ |
| whole run             | 6.48% | 10.94%         | -53.38%  | -52.91%            |
| through 2020 (judged) | 8.04% | 9.41%          | -53.38%  | -52.91%            |
| from 2021 (context)   | 2.15% | 15.38%         | -27.30%  | -22.37%            |

One continuous run, split at the first valuation of 2021. A portfolio is judged on the years through 2020; the later years are context (decision 85.1).

## Per-year results (era slice)

| year              | strategy | benchmark | excess  | n_buys | mean_pick_score |
| ----------------- | -------- | --------- | ------- | ------ | --------------- |
| 2005              | -3.26%   | 7.18%     | -10.44% | 22     | -366.5000       |
| 2006              | -0.69%   | 13.64%    | -14.33% | 24     | -379.6667       |
| 2007              | -7.84%   | 4.40%     | -12.24% | 19     | -353.5088       |
| 2008 (GFC)        | -33.27%  | -34.33%   | 1.06%   | 21     | -296.9048       |
| 2009 (GFC)        | 20.95%   | 24.75%    | -3.80%  | 20     | -215.4667       |
| 2010              | 23.48%   | 14.31%    | 9.17%   | 18     | -369.1111       |
| 2011              | 15.77%   | 2.45%     | 13.32%  | 20     | -293.1500       |
| 2012              | 11.38%   | 17.10%    | -5.72%  | 16     | -203.8542       |
| 2013              | 21.83%   | 27.76%    | -5.94%  | 19     | -257.8421       |
| 2014              | 12.62%   | 14.50%    | -1.88%  | 19     | -297.7368       |
| 2015              | 13.88%   | -0.11%    | 13.99%  | 13     | -199.5897       |
| 2016              | 11.69%   | 14.46%    | -2.77%  | 15     | -196.3778       |
| 2017              | 21.96%   | 21.64%    | 0.32%   | 16     | -293.3958       |
| 2018              | 9.18%    | -5.14%    | 14.32%  | 16     | -256.1875       |
| 2019              | 22.37%   | 32.31%    | -9.94%  | 16     | -209.3333       |
| 2020 (COVID)      | 6.56%    | 15.68%    | -9.12%  | 20     | -200.2000       |
| 2021              | -1.75%   | 31.28%    | -33.03% | 24     | -360.9028       |
| 2022 (rate-shock) | -16.20%  | -18.99%   | 2.78%   | 24     | -235.0278       |
| 2023              | 7.60%    | 26.01%    | -18.41% | 17     | -227.8824       |
| 2024              | 16.22%   | 25.28%    | -9.06%  | 20     | -275.3500       |
| 2025              | 7.20%    | 18.22%    | -11.02% | 14     | -239.4048       |
| 2026              | 2.12%    | 12.68%    | -10.57% | 16     | -288.4583       |

**Defensive hypothesis:** Benchmark down-years in window: 4; strategy lost less (positive excess) in 4 of them. See the tagged rows above — few, correlated observations, wide uncertainty.

## Strategy definition

- signal: 3 walk-forward model(s), combined by `mean_rank`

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
| Healthcare             | 72   | 17.60% |
| Industrials            | 66   | 16.14% |
| Technology             | 61   | 14.91% |
| Consumer Cyclical      | 60   | 14.67% |
| Consumer Defensive     | 52   | 12.71% |
| Communication Services | 29   | 7.09%  |
| Basic Materials        | 28   | 6.85%  |
| Financial Services     | 20   | 4.89%  |
| Energy                 | 14   | 3.42%  |
| Real Estate            | 5    | 1.22%  |
| Utilities              | 2    | 0.49%  |

| year | buys | stocks | groups | largest_group          | largest_share |
| ---- | ---- | ------ | ------ | ---------------------- | ------------- |
| 2005 | 22   | 22     | 9      | Industrials            | 18.18%        |
| 2006 | 24   | 23     | 9      | Healthcare             | 20.83%        |
| 2007 | 19   | 19     | 9      | Healthcare             | 15.79%        |
| 2008 | 21   | 21     | 8      | Healthcare             | 19.05%        |
| 2009 | 20   | 20     | 9      | Healthcare             | 25.00%        |
| 2010 | 18   | 17     | 7      | Technology             | 22.22%        |
| 2011 | 20   | 20     | 9      | Healthcare             | 15.00%        |
| 2012 | 16   | 15     | 8      | Technology             | 18.75%        |
| 2013 | 19   | 19     | 5      | Communication Services | 26.32%        |
| 2014 | 19   | 19     | 7      | Consumer Cyclical      | 21.05%        |
| 2015 | 13   | 13     | 8      | Healthcare             | 23.08%        |
| 2016 | 15   | 15     | 6      | Healthcare             | 33.33%        |
| 2017 | 16   | 16     | 8      | Consumer Cyclical      | 18.75%        |
| 2018 | 16   | 15     | 7      | Industrials            | 25.00%        |
| 2019 | 16   | 16     | 6      | Healthcare             | 25.00%        |
| 2020 | 20   | 20     | 8      | Consumer Defensive     | 20.00%        |
| 2021 | 24   | 24     | 8      | Healthcare             | 20.83%        |
| 2022 | 24   | 24     | 9      | Healthcare             | 25.00%        |
| 2023 | 17   | 17     | 7      | Industrials            | 23.53%        |
| 2024 | 20   | 19     | 7      | Consumer Cyclical      | 20.00%        |
| 2025 | 14   | 14     | 7      | Technology             | 28.57%        |
| 2026 | 16   | 16     | 7      | Industrials            | 18.75%        |

## What the buys went on to do

Every buy read on its own, over the 1, 3 years after its trade date, from the price panel: `mean_excess` and `median_excess` are the buys' annualized return minus the benchmark's over the same dates, `beat` the share above it, `lost` the share with a negative return, `early_exit` the share that stopped printing before the horizon (they exit at the final print and the proceeds ride the benchmark to the horizon, as a portfolio reinvests what an acquisition pays out). `n` counts the buys whose horizon ends inside the valuation window. One buy that opened a position, one vote, no costs, and read to the horizon whether or not the portfolio held it that long: this reads the selection, where the headline reads the portfolio.

| year     | buys | n_1y | mean_excess_1y | median_excess_1y | beat_1y | lost_1y | early_exit_1y | n_3y | mean_excess_3y | median_excess_3y | beat_3y | lost_3y | early_exit_3y |
| -------- | ---- | ---- | -------------- | ---------------- | ------- | ------- | ------------- | ---- | -------------- | ---------------- | ------- | ------- | ------------- |
| 2005     | 22   | 22   | -10.05%        | -5.33%           | 22.73%  | 36.36%  | 0.00%         | 22   | -3.77%         | 1.34%            | 54.55%  | 27.27%  | 18.18%        |
| 2006     | 24   | 24   | -11.06%        | -13.36%          | 25.00%  | 45.83%  | 8.33%         | 24   | -1.08%         | 1.83%            | 58.33%  | 83.33%  | 8.33%         |
| 2007     | 19   | 19   | 1.93%          | 0.91%            | 52.63%  | 73.68%  | 5.26%         | 19   | 6.39%          | 7.94%            | 73.68%  | 52.63%  | 15.79%        |
| 2008     | 21   | 21   | 6.11%          | 3.58%            | 61.90%  | 95.24%  | 0.00%         | 21   | 5.43%          | 6.11%            | 76.19%  | 23.81%  | 4.76%         |
| 2009     | 20   | 20   | 9.31%          | 8.84%            | 55.00%  | 25.00%  | 10.00%        | 20   | 0.60%          | 0.63%            | 55.00%  | 10.00%  | 20.00%        |
| 2010     | 18   | 18   | 16.32%         | 16.85%           | 66.67%  | 11.11%  | 0.00%         | 18   | 8.30%          | 7.95%            | 83.33%  | 5.56%   | 5.56%         |
| 2011     | 20   | 20   | 5.52%          | 2.35%            | 60.00%  | 25.00%  | 10.00%        | 20   | 3.67%          | 3.06%            | 60.00%  | 5.00%   | 15.00%        |
| 2012     | 16   | 16   | 1.07%          | -1.34%           | 50.00%  | 18.75%  | 0.00%         | 16   | -8.67%         | -4.24%           | 31.25%  | 18.75%  | 0.00%         |
| 2013     | 19   | 19   | -1.09%         | -2.26%           | 47.37%  | 21.05%  | 0.00%         | 19   | -1.66%         | 0.98%            | 57.89%  | 31.58%  | 0.00%         |
| 2014     | 19   | 19   | 9.73%          | 13.84%           | 78.95%  | 15.79%  | 0.00%         | 19   | 2.18%          | 3.17%            | 52.63%  | 15.79%  | 5.26%         |
| 2015     | 13   | 13   | 7.28%          | -0.15%           | 46.15%  | 30.77%  | 0.00%         | 13   | 1.21%          | 1.52%            | 61.54%  | 15.38%  | 0.00%         |
| 2016     | 15   | 15   | 1.57%          | -0.66%           | 46.67%  | 6.67%   | 6.67%         | 15   | 3.48%          | 4.50%            | 60.00%  | 13.33%  | 6.67%         |
| 2017     | 16   | 16   | 6.38%          | 1.01%            | 50.00%  | 18.75%  | 0.00%         | 16   | 4.87%          | 4.45%            | 56.25%  | 18.75%  | 25.00%        |
| 2018     | 16   | 16   | 11.91%         | 6.83%            | 81.25%  | 12.50%  | 0.00%         | 16   | 5.65%          | 1.00%            | 50.00%  | 6.25%   | 6.25%         |
| 2019     | 16   | 16   | -6.72%         | -13.85%          | 37.50%  | 31.25%  | 0.00%         | 16   | -6.37%         | -7.61%           | 12.50%  | 25.00%  | 0.00%         |
| 2020     | 20   | 20   | -12.03%        | -0.51%           | 50.00%  | 15.00%  | 0.00%         | 20   | -2.49%         | -1.15%           | 45.00%  | 20.00%  | 10.00%        |
| 2021     | 24   | 24   | -21.97%        | -20.95%          | 16.67%  | 66.67%  | 0.00%         | 24   | -21.27%        | -13.17%          | 12.50%  | 54.17%  | 0.00%         |
| 2022     | 24   | 24   | 4.86%          | 2.61%            | 58.33%  | 50.00%  | 0.00%         | 24   | -4.55%         | -6.14%           | 33.33%  | 16.67%  | 4.17%         |
| 2023     | 17   | 17   | -10.29%        | -13.44%          | 17.65%  | 41.18%  | 0.00%         | 13   | -20.19%        | -18.97%          | 0.00%   | 38.46%  | 0.00%         |
| 2024     | 20   | 20   | -0.29%         | -4.66%           | 40.00%  | 20.00%  | 0.00%         | 0    | —              | —                | —       | —       | —             |
| 2025     | 14   | 13   | -19.26%        | -22.54%          | 23.08%  | 53.85%  | 0.00%         | 0    | —              | —                | —       | —       | —             |
| 2026     | 16   | 0    | —              | —                | —       | —       | —             | 0    | —              | —                | —       | —       | —             |
| all buys | 409  | 392  | -0.84%         | -1.48%           | 46.68%  | 35.46%  | 2.04%         | 355  | -1.59%         | -0.10%           | 49.58%  | 26.76%  | 7.89%         |

### Against the stocks they were chosen from

The same reading for every candidate of every rebalance (each stock that passed the screens and had a quote), equal-weighted: `candidates_excess` is their mean annualized return minus the benchmark's, `vs_candidates` the buys' mean minus theirs, `*_lost` the shares with a negative return. `peers_excess` is the mean, over the buys, of the candidates of the same rebalance in the same band of `log_marketcap_rank` (20 bands), and `vs_peers` the buys' mean lead over them. **Read `vs_peers` for the selection.** Against a capitalization-weighted benchmark the average small stock trails by a wide margin in every period, so a ranking that only prefers large companies beats `candidates` without choosing well among them; and when `candidates_excess` and `peers_excess` are far below zero, the benchmark outran equal-weighted stocks of every kind and no equal-weighted selection from this universe kept up with it.

Over 3 years:

| year     | buys | buys_excess | candidates_excess | vs_candidates | peers_excess | vs_peers | buys_lost | candidates_lost | peers_lost |
| -------- | ---- | ----------- | ----------------- | ------------- | ------------ | -------- | --------- | --------------- | ---------- |
| 2005     | 22   | -3.77%      | -7.65%            | 3.88%         | -3.51%       | -0.26%   | 27.27%    | 51.93%          | 43.32%     |
| 2006     | 24   | -1.08%      | -9.20%            | 8.12%         | -2.12%       | 1.04%    | 83.33%    | 77.47%          | 73.44%     |
| 2007     | 19   | 6.39%       | -6.61%            | 12.99%        | -0.02%       | 6.40%    | 52.63%    | 69.62%          | 67.44%     |
| 2008     | 21   | 5.43%       | -1.41%            | 6.84%         | 1.14%        | 4.29%    | 23.81%    | 42.57%          | 40.70%     |
| 2009     | 20   | 0.60%       | -0.01%            | 0.61%         | 2.60%        | -2.00%   | 10.00%    | 24.96%          | 15.78%     |
| 2010     | 18   | 8.30%       | -5.91%            | 14.21%        | -0.66%       | 8.96%    | 5.56%     | 27.42%          | 17.56%     |
| 2011     | 20   | 3.67%       | -7.68%            | 11.35%        | -3.45%       | 7.12%    | 5.00%     | 27.47%          | 15.65%     |
| 2012     | 16   | -8.67%      | -7.07%            | -1.60%        | -2.56%       | -6.11%   | 18.75%    | 27.79%          | 18.73%     |
| 2013     | 19   | -1.66%      | -10.38%           | 8.72%         | -4.93%       | 3.27%    | 31.58%    | 39.52%          | 26.75%     |
| 2014     | 19   | 2.18%       | -11.40%           | 13.57%        | -4.71%       | 6.89%    | 15.79%    | 41.08%          | 29.91%     |
| 2015     | 13   | 1.21%       | -10.39%           | 11.59%        | -4.20%       | 5.41%    | 15.38%    | 37.61%          | 25.70%     |
| 2016     | 15   | 3.48%       | -9.18%            | 12.66%        | -4.55%       | 8.03%    | 13.33%    | 35.01%          | 25.54%     |
| 2017     | 16   | 4.87%       | -14.54%           | 19.41%        | -8.68%       | 13.54%   | 18.75%    | 50.60%          | 42.39%     |
| 2018     | 16   | 5.65%       | -11.65%           | 17.29%        | -4.54%       | 10.19%   | 6.25%     | 36.68%          | 21.37%     |
| 2019     | 16   | -6.37%      | -11.93%           | 5.56%         | -5.63%       | -0.74%   | 25.00%    | 39.82%          | 25.06%     |
| 2020     | 20   | -2.49%      | -8.77%            | 6.28%         | -2.62%       | 0.13%    | 20.00%    | 39.44%          | 24.95%     |
| 2021     | 24   | -21.27%     | -21.47%           | 0.21%         | -12.70%      | -8.57%   | 54.17%    | 56.31%          | 46.67%     |
| 2022     | 24   | -4.55%      | -22.27%           | 17.72%        | -9.38%       | 4.82%    | 16.67%    | 52.54%          | 38.32%     |
| 2023     | 13   | -20.19%     | -21.29%           | 1.10%         | -11.27%      | -8.92%   | 38.46%    | 46.03%          | 30.54%     |
| all buys | 355  | -1.59%      | -10.29%           | 8.69%         | -4.26%       | 2.66%    | 26.76%    | 44.04%          | 34.50%     |

Over 1 year:

| year     | buys | buys_excess | candidates_excess | vs_candidates | peers_excess | vs_peers | buys_lost | candidates_lost | peers_lost |
| -------- | ---- | ----------- | ----------------- | ------------- | ------------ | -------- | --------- | --------------- | ---------- |
| 2005     | 22   | -10.05%     | 5.25%             | -15.30%       | 3.93%        | -13.99%  | 36.36%    | 38.73%          | 36.73%     |
| 2006     | 24   | -11.06%     | -0.15%            | -10.91%       | 2.18%        | -13.24%  | 45.83%    | 38.08%          | 24.76%     |
| 2007     | 19   | 1.93%       | -7.00%            | 8.93%         | 2.18%        | -0.25%   | 73.68%    | 73.36%          | 67.93%     |
| 2008     | 21   | 6.11%       | 4.28%             | 1.83%         | 0.92%        | 5.19%    | 95.24%    | 73.80%          | 80.68%     |
| 2009     | 20   | 9.31%       | 31.66%            | -22.35%       | 17.22%       | -7.92%   | 25.00%    | 23.03%          | 16.07%     |
| 2010     | 18   | 16.32%      | 5.09%             | 11.23%        | 9.08%        | 7.24%    | 11.11%    | 33.28%          | 23.02%     |
| 2011     | 20   | 5.52%       | -7.55%            | 13.07%        | -4.89%       | 10.41%   | 25.00%    | 48.29%          | 36.11%     |
| 2012     | 16   | 1.07%       | 3.72%             | -2.65%        | 2.27%        | -1.20%   | 18.75%    | 27.49%          | 20.89%     |
| 2013     | 19   | -1.09%      | 1.72%             | -2.80%        | 0.43%        | -1.52%   | 21.05%    | 28.73%          | 19.01%     |
| 2014     | 19   | 9.73%       | -7.02%            | 16.74%        | -2.79%       | 12.51%   | 15.79%    | 47.37%          | 37.08%     |
| 2015     | 13   | 7.28%       | -9.45%            | 16.73%        | -3.06%       | 10.33%   | 30.77%    | 56.17%          | 46.92%     |
| 2016     | 15   | 1.57%       | 2.15%             | -0.57%        | -2.15%       | 3.72%    | 6.67%     | 30.43%          | 25.08%     |
| 2017     | 16   | 6.38%       | -1.39%            | 7.77%         | -1.93%       | 8.31%    | 18.75%    | 40.54%          | 32.01%     |
| 2018     | 16   | 11.91%      | -9.90%            | 21.81%        | -1.30%       | 13.21%   | 12.50%    | 53.76%          | 44.58%     |
| 2019     | 16   | -6.72%      | -9.73%            | 3.02%         | -4.89%       | -1.82%   | 31.25%    | 55.97%          | 42.37%     |
| 2020     | 20   | -12.03%     | 33.15%            | -45.18%       | 3.85%        | -15.89%  | 15.00%    | 22.31%          | 14.49%     |
| 2021     | 24   | -21.97%     | -16.35%           | -5.62%        | -10.32%      | -11.66%  | 66.67%    | 66.45%          | 60.57%     |
| 2022     | 24   | 4.86%       | -11.56%           | 16.42%        | -1.78%       | 6.63%    | 50.00%    | 58.37%          | 52.00%     |
| 2023     | 17   | -10.29%     | -17.92%           | 7.64%         | -9.97%       | -0.32%   | 41.18%    | 46.09%          | 31.17%     |
| 2024     | 20   | -0.29%      | -10.68%           | 10.39%        | -4.37%       | 4.07%    | 20.00%    | 53.22%          | 38.90%     |
| 2025     | 13   | -19.26%     | 10.29%            | -29.55%       | 0.09%        | -19.36%  | 53.85%    | 40.92%          | 37.12%     |
| all buys | 392  | -0.84%      | -0.84%            | -0.00%        | -0.18%       | -0.66%   | 35.46%    | 46.04%          | 38.05%     |

## Coverage & diagnostics

- rebalance months: 260; months with **no** qualifying candidate: 0; with fewer than top_k=10 candidates: 0; with no purchase: 58
- mean stocks in the point-in-time cross-section: 4063.3 (min 3639)
- mean after the per-model min_score floor: 4063.3 (min 3639)
- mean after the column filters: 4063.3 (min 3639)
- mean after the investability filter: 3244.4 (min 2912)
- mean with a tradable quote: 3164.5 (min 2860)
- holdings sold because they fell below the selling line (30): 397
- turnover: 180% of the portfolio sold a year, mean over the run; cash held: 0.0% of the portfolio, mean over the valuation dates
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

- backtest configurations tried against dataset `1.5.1`: 14 (this one included; every run is logged, failures too)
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

- equity_curve: `reports/backtest/bt89_c_n10_l30_fbf87cb3b7d246ec_equity.csv`
- trades: `reports/backtest/bt89_c_n10_l30_fbf87cb3b7d246ec_trades.csv`
- rebalances: `reports/backtest/bt89_c_n10_l30_fbf87cb3b7d246ec_rebalances.csv`
- equity_plot: `reports/backtest/bt89_c_n10_l30_fbf87cb3b7d246ec_equity.png`
