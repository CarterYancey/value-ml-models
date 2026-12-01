# Portfolio backtest — bt89_b1_floor_equal

- run `1d1e9c8dfc51`, git `d730489ca77ced32fe1c9f823c6f5409a3323bb0`, backtest config `317e1eb2672ab2d5`
- dataset `1.5.1` (sha256 `225174868902e363fa8e78a42edfd661fb67fdaaac0fa5b03d073524d2776682`), price panel `prices_v1.0` (benchmark `SPY`)
- buy window: 2005–2026 (last buy 2026-08-21), valuation through 2026-08-21; trade years past a bundle's walk-forward folds are served by `model_update = "refit"` (see the bundle list below)
- both legs start with 10,000.00 on the first trading day and receive nothing more; the strategy trades on the first trading day of each month, the benchmark is bought once, in fractional shares, and held

**These are simulated, cost-adjusted paper results under the assumptions below — not live performance.** Scores come from walk-forward fold models (each trade year scored by a model trained, purged and embargoed, on years before it); deployment bundles are never backtested.

## Headline

| leg       | initial_cash | final_value | cagr   | max_drawdown | costs_paid |
| --------- | ------------ | ----------- | ------ | ------------ | ---------- |
| strategy  | 10,000.00    | 68,085.49   | 9.27%  | -59.14%      | 328.61     |
| benchmark | 10,000.00    | 94,388.84   | 10.94% | -52.91%      | 0.00       |

`cagr` is the annual growth of the starting sum into the final value, the metric of record. Not comparable with reports written before decision 87, whose legs received monthly deposits and whose `cagr` was money-weighted.

## By period

| period                | cagr  | benchmark_cagr | drawdown | benchmark_drawdown |
| --------------------- | ----- | -------------- | -------- | ------------------ |
| whole run             | 9.27% | 10.94%         | -59.14%  | -52.91%            |
| through 2020 (judged) | 9.16% | 9.41%          | -59.14%  | -52.91%            |
| from 2021 (context)   | 9.59% | 15.38%         | -27.65%  | -22.37%            |

One continuous run, split at the first valuation of 2021. A portfolio is judged on the years through 2020; the later years are context (decision 85.1).

## Per-year results (era slice)

| year              | strategy | benchmark | excess  | n_buys | mean_pick_score |
| ----------------- | -------- | --------- | ------- | ------ | --------------- |
| 2005              | 7.21%    | 7.18%     | 0.03%   | 4145   | -1925.5361      |
| 2006              | 14.35%   | 13.64%    | 0.70%   | 531    | -2135.5687      |
| 2007              | 1.43%    | 4.40%     | -2.97%  | 567    | -2323.3845      |
| 2008 (GFC)        | -41.50%  | -34.33%   | -7.18%  | 407    | -2272.7445      |
| 2009 (GFC)        | 44.07%   | 24.75%    | 19.32%  | 358    | -1756.0726      |
| 2010              | 27.09%   | 14.31%    | 12.78%  | 389    | -1855.8740      |
| 2011              | -4.16%   | 2.45%     | -6.61%  | 373    | -1973.7399      |
| 2012              | 17.02%   | 17.10%    | -0.08%  | 335    | -1980.4090      |
| 2013              | 35.49%   | 27.76%    | 7.73%   | 360    | -2043.3972      |
| 2014              | 7.32%    | 14.50%    | -7.18%  | 485    | -2077.8660      |
| 2015              | -5.52%   | -0.11%    | -5.41%  | 459    | -2194.7473      |
| 2016              | 15.15%   | 14.46%    | 0.69%   | 350    | -2032.0114      |
| 2017              | 18.20%   | 21.64%    | -3.44%  | 433    | -2060.7783      |
| 2018              | -8.87%   | -5.14%    | -3.73%  | 467    | -2094.7152      |
| 2019              | 27.05%   | 32.31%    | -5.26%  | 443    | -2026.3499      |
| 2020 (COVID)      | 25.74%   | 15.68%    | 10.06%  | 602    | -1945.7425      |
| 2021              | 19.55%   | 31.28%    | -11.73% | 1338   | -2256.7287      |
| 2022 (rate-shock) | -22.60%  | -18.99%   | -3.62%  | 888    | -2434.8052      |
| 2023              | 20.17%   | 26.01%    | -5.84%  | 571    | -2264.9229      |
| 2024              | 15.85%   | 25.28%    | -9.44%  | 501    | -2355.0399      |
| 2025              | 11.76%   | 18.22%    | -6.46%  | 565    | -2180.1752      |
| 2026              | 16.31%   | 12.68%    | 3.63%   | 556    | -2129.9424      |

**Defensive hypothesis:** Benchmark down-years in window: 4; strategy lost less (positive excess) in 0 of them. See the tagged rows above — few, correlated observations, wide uncertainty.

## Strategy definition

- signal: 1 walk-forward model(s), combined by `mean_rank`

- filters (NULL fails any screen):
- (none)
- investability filter:
- `dollar_volume_3m_rank >= 0.2`
- selection: top 10000 by combined score, `equal`-weighted; strategy `hold_top_k`
- a holding is sold once it is no longer among the month's top 10000; one that still is, is never sold or trimmed, so weights drift. Cash buys the new picks towards their target weights first, then tops up holdings below theirs
- costs: 35.0 bps per side (benchmark 0.0 bps)

## What was bought, by `sector`

Shares of the number of buys. A portfolio whose buys sit in one group is one bet, however many stocks it holds.

| group                  | buys | share  |
| ---------------------- | ---- | ------ |
| Healthcare             | 4007 | 26.50% |
| Technology             | 2806 | 18.55% |
| Industrials            | 1828 | 12.09% |
| Consumer Cyclical      | 1516 | 10.02% |
| Financial Services     | 1316 | 8.70%  |
| Energy                 | 904  | 5.98%  |
| Communication Services | 758  | 5.01%  |
| Consumer Defensive     | 655  | 4.33%  |
| Basic Materials        | 601  | 3.97%  |
| Real Estate            | 456  | 3.02%  |
| Utilities              | 264  | 1.75%  |
| unknown                | 12   | 0.08%  |

| year | buys | stocks | groups | largest_group      | largest_share |
| ---- | ---- | ------ | ------ | ------------------ | ------------- |
| 2005 | 4145 | 4071   | 12     | Technology         | 23.28%        |
| 2006 | 531  | 509    | 12     | Technology         | 21.47%        |
| 2007 | 567  | 551    | 11     | Technology         | 25.40%        |
| 2008 | 407  | 395    | 11     | Healthcare         | 22.85%        |
| 2009 | 358  | 340    | 12     | Healthcare         | 26.54%        |
| 2010 | 389  | 375    | 11     | Technology         | 21.85%        |
| 2011 | 373  | 367    | 11     | Technology         | 23.32%        |
| 2012 | 335  | 327    | 11     | Technology         | 22.39%        |
| 2013 | 360  | 349    | 11     | Healthcare         | 25.83%        |
| 2014 | 485  | 471    | 12     | Healthcare         | 30.10%        |
| 2015 | 459  | 451    | 11     | Healthcare         | 37.69%        |
| 2016 | 350  | 336    | 11     | Healthcare         | 38.57%        |
| 2017 | 433  | 429    | 11     | Healthcare         | 33.03%        |
| 2018 | 467  | 456    | 11     | Healthcare         | 40.04%        |
| 2019 | 443  | 427    | 11     | Healthcare         | 41.53%        |
| 2020 | 602  | 586    | 11     | Healthcare         | 44.02%        |
| 2021 | 1338 | 1286   | 11     | Healthcare         | 27.65%        |
| 2022 | 888  | 858    | 11     | Financial Services | 28.27%        |
| 2023 | 571  | 547    | 11     | Healthcare         | 35.55%        |
| 2024 | 501  | 473    | 12     | Healthcare         | 40.52%        |
| 2025 | 565  | 536    | 11     | Healthcare         | 30.62%        |
| 2026 | 556  | 549    | 11     | Healthcare         | 28.24%        |

## What the buys went on to do

Every buy read on its own, over the 1, 3 years after its trade date, from the price panel: `mean_excess` and `median_excess` are the buys' annualized return minus the benchmark's over the same dates, `beat` the share above it, `lost` the share with a negative return, `early_exit` the share that stopped printing before the horizon (they exit at the final print and the proceeds ride the benchmark to the horizon, as a portfolio reinvests what an acquisition pays out). `n` counts the buys whose horizon ends inside the valuation window. One buy that opened a position, one vote, no costs, and read to the horizon whether or not the portfolio held it that long: this reads the selection, where the headline reads the portfolio.

| year     | buys  | n_1y  | mean_excess_1y | median_excess_1y | beat_1y | lost_1y | early_exit_1y | n_3y  | mean_excess_3y | median_excess_3y | beat_3y | lost_3y | early_exit_3y |
| -------- | ----- | ----- | -------------- | ---------------- | ------- | ------- | ------------- | ----- | -------------- | ---------------- | ------- | ------- | ------------- |
| 2005     | 4145  | 4145  | 1.20%          | -4.81%           | 44.37%  | 46.34%  | 4.51%         | 4145  | -8.22%         | -5.31%           | 40.31%  | 45.62%  | 18.58%        |
| 2006     | 531   | 531   | 7.82%          | -3.94%           | 47.08%  | 37.48%  | 4.14%         | 531   | -15.26%        | -13.79%          | 31.83%  | 79.85%  | 17.51%        |
| 2007     | 567   | 567   | -10.38%        | -20.92%          | 32.10%  | 74.78%  | 4.23%         | 567   | -13.32%        | -11.19%          | 32.63%  | 77.78%  | 20.11%        |
| 2008     | 407   | 407   | -3.23%         | -13.63%          | 39.07%  | 80.59%  | 5.41%         | 407   | -8.02%         | -6.07%           | 43.00%  | 57.25%  | 21.62%        |
| 2009     | 358   | 358   | 17.93%         | -9.09%           | 44.69%  | 41.34%  | 10.89%        | 358   | -12.15%        | -8.45%           | 34.64%  | 40.78%  | 22.35%        |
| 2010     | 389   | 389   | -6.11%         | -14.96%          | 35.22%  | 51.41%  | 5.66%         | 389   | -20.55%        | -17.64%          | 31.62%  | 52.96%  | 19.28%        |
| 2011     | 373   | 373   | -17.65%        | -25.44%          | 30.03%  | 59.52%  | 4.56%         | 373   | -17.27%        | -15.22%          | 31.64%  | 47.45%  | 16.62%        |
| 2012     | 335   | 335   | -5.09%         | -10.12%          | 39.10%  | 45.37%  | 7.46%         | 335   | -13.36%        | -11.23%          | 37.31%  | 45.07%  | 18.21%        |
| 2013     | 360   | 360   | 6.10%          | -12.45%          | 41.67%  | 39.72%  | 3.06%         | 360   | -19.21%        | -15.53%          | 31.11%  | 53.89%  | 13.33%        |
| 2014     | 485   | 485   | -15.80%        | -23.40%          | 32.16%  | 61.86%  | 2.06%         | 485   | -22.61%        | -22.01%          | 24.74%  | 63.30%  | 13.61%        |
| 2015     | 459   | 459   | -21.22%        | -29.57%          | 26.80%  | 68.85%  | 3.49%         | 459   | -23.66%        | -19.53%          | 25.05%  | 60.13%  | 16.56%        |
| 2016     | 350   | 350   | -14.66%        | -19.01%          | 34.29%  | 52.00%  | 4.29%         | 350   | -22.49%        | -17.71%          | 29.43%  | 53.14%  | 16.29%        |
| 2017     | 433   | 433   | -12.36%        | -20.49%          | 33.03%  | 54.27%  | 4.16%         | 433   | -27.53%        | -28.18%          | 20.55%  | 69.05%  | 17.78%        |
| 2018     | 467   | 467   | -21.39%        | -31.51%          | 24.20%  | 68.09%  | 2.78%         | 467   | -20.13%        | -22.02%          | 25.91%  | 54.82%  | 13.92%        |
| 2019     | 443   | 443   | -2.18%         | -26.84%          | 32.05%  | 57.34%  | 4.74%         | 443   | -25.36%        | -25.34%          | 18.51%  | 62.53%  | 11.74%        |
| 2020     | 602   | 602   | 20.40%         | -21.52%          | 37.21%  | 42.03%  | 2.82%         | 602   | -36.53%        | -38.88%          | 15.12%  | 72.26%  | 15.28%        |
| 2021     | 1338  | 1338  | -31.25%        | -33.58%          | 17.71%  | 80.64%  | 1.87%         | 1338  | -34.69%        | -31.56%          | 17.56%  | 64.13%  | 33.93%        |
| 2022     | 888   | 888   | -14.80%        | -12.05%          | 39.19%  | 53.38%  | 9.91%         | 888   | -31.51%        | -21.82%          | 23.09%  | 54.39%  | 43.92%        |
| 2023     | 571   | 571   | -35.56%        | -44.67%          | 19.79%  | 54.82%  | 14.54%        | 435   | -40.94%        | -35.43%          | 14.94%  | 60.00%  | 42.07%        |
| 2024     | 501   | 501   | -28.68%        | -45.55%          | 20.36%  | 62.67%  | 10.38%        | 0     | —              | —                | —       | —       | —             |
| 2025     | 565   | 405   | -15.96%        | -31.84%          | 22.96%  | 55.56%  | 6.67%         | 0     | —              | —                | —       | —       | —             |
| 2026     | 556   | 0     | —              | —                | —       | —       | —             | 0     | —              | —                | —       | —       | —             |
| all buys | 15123 | 14407 | -8.52%         | -16.22%          | 34.94%  | 55.53%  | 5.23%         | 13365 | -19.43%        | -13.94%          | 30.14%  | 56.12%  | 21.72%        |

### Against the stocks they were chosen from

The same reading for every candidate of every rebalance (each stock that passed the screens and had a quote), equal-weighted: `candidates_excess` is their mean annualized return minus the benchmark's, `vs_candidates` the buys' mean minus theirs, `*_lost` the shares with a negative return. `peers_excess` is the mean, over the buys, of the candidates of the same rebalance in the same band of `log_marketcap_rank` (20 bands), and `vs_peers` the buys' mean lead over them. **Read `vs_peers` for the selection.** Against a capitalization-weighted benchmark the average small stock trails by a wide margin in every period, so a ranking that only prefers large companies beats `candidates` without choosing well among them; and when `candidates_excess` and `peers_excess` are far below zero, the benchmark outran equal-weighted stocks of every kind and no equal-weighted selection from this universe kept up with it.

Over 3 years:

| year     | buys  | buys_excess | candidates_excess | vs_candidates | peers_excess | vs_peers | buys_lost | candidates_lost | peers_lost |
| -------- | ----- | ----------- | ----------------- | ------------- | ------------ | -------- | --------- | --------------- | ---------- |
| 2005     | 4145  | -8.22%      | -7.65%            | -0.57%        | -8.57%       | 0.35%    | 45.62%    | 51.93%          | 45.82%     |
| 2006     | 531   | -15.26%     | -9.20%            | -6.06%        | -17.51%      | 2.25%    | 79.85%    | 77.47%          | 82.81%     |
| 2007     | 567   | -13.32%     | -6.61%            | -6.71%        | -15.08%      | 1.76%    | 77.78%    | 69.62%          | 77.25%     |
| 2008     | 407   | -8.02%      | -1.41%            | -6.61%        | -9.05%       | 1.02%    | 57.25%    | 42.57%          | 55.82%     |
| 2009     | 358   | -12.15%     | -0.01%            | -12.14%       | -6.03%       | -6.12%   | 40.78%    | 24.96%          | 39.12%     |
| 2010     | 389   | -20.55%     | -5.91%            | -14.65%       | -14.81%      | -5.74%   | 52.96%    | 27.42%          | 45.12%     |
| 2011     | 373   | -17.27%     | -7.68%            | -9.59%        | -18.80%      | 1.53%    | 47.45%    | 27.47%          | 46.66%     |
| 2012     | 335   | -13.36%     | -7.07%            | -6.28%        | -15.99%      | 2.64%    | 45.07%    | 27.79%          | 43.33%     |
| 2013     | 360   | -19.21%     | -10.38%           | -8.83%        | -18.46%      | -0.75%   | 53.89%    | 39.52%          | 52.18%     |
| 2014     | 485   | -22.61%     | -11.40%           | -11.21%       | -22.86%      | 0.25%    | 63.30%    | 41.08%          | 57.58%     |
| 2015     | 459   | -23.66%     | -10.39%           | -13.28%       | -21.94%      | -1.72%   | 60.13%    | 37.61%          | 52.44%     |
| 2016     | 350   | -22.49%     | -9.18%            | -13.31%       | -24.15%      | 1.66%    | 53.14%    | 35.01%          | 55.40%     |
| 2017     | 433   | -27.53%     | -14.54%           | -12.99%       | -27.95%      | 0.42%    | 69.05%    | 50.60%          | 67.16%     |
| 2018     | 467   | -20.13%     | -11.65%           | -8.48%        | -22.51%      | 2.38%    | 54.82%    | 36.68%          | 53.87%     |
| 2019     | 443   | -25.36%     | -11.93%           | -13.43%       | -22.28%      | -3.08%   | 62.53%    | 39.82%          | 55.96%     |
| 2020     | 602   | -36.53%     | -8.77%            | -27.76%       | -20.54%      | -15.99%  | 72.26%    | 39.44%          | 56.19%     |
| 2021     | 1338  | -34.69%     | -21.47%           | -13.22%       | -33.62%      | -1.07%   | 64.13%    | 56.31%          | 66.18%     |
| 2022     | 888   | -31.51%     | -22.27%           | -9.24%        | -34.61%      | 3.11%    | 54.39%    | 52.54%          | 65.48%     |
| 2023     | 435   | -40.94%     | -21.29%           | -19.65%       | -38.63%      | -2.31%   | 60.00%    | 46.03%          | 64.15%     |
| all buys | 13365 | -19.43%     | -10.29%           | -9.14%        | -18.78%      | -0.65%   | 56.12%    | 44.04%          | 55.48%     |

Over 1 year:

| year     | buys  | buys_excess | candidates_excess | vs_candidates | peers_excess | vs_peers | buys_lost | candidates_lost | peers_lost |
| -------- | ----- | ----------- | ----------------- | ------------- | ------------ | -------- | --------- | --------------- | ---------- |
| 2005     | 4145  | 1.20%       | 5.25%             | -4.05%        | 0.63%        | 0.57%    | 46.34%    | 38.73%          | 46.66%     |
| 2006     | 531   | 7.82%       | -0.15%            | 7.97%         | 14.78%       | -6.96%   | 37.48%    | 38.08%          | 46.01%     |
| 2007     | 567   | -10.38%     | -7.00%            | -3.38%        | -15.39%      | 5.01%    | 74.78%    | 73.36%          | 76.21%     |
| 2008     | 407   | -3.23%      | 4.28%             | -7.51%        | -3.00%       | -0.23%   | 80.59%    | 73.80%          | 80.76%     |
| 2009     | 358   | 17.93%      | 31.66%            | -13.73%       | 50.47%       | -32.55%  | 41.34%    | 23.03%          | 35.01%     |
| 2010     | 389   | -6.11%      | 5.09%             | -11.20%       | 6.08%        | -12.19%  | 51.41%    | 33.28%          | 43.12%     |
| 2011     | 373   | -17.65%     | -7.55%            | -10.11%       | -18.90%      | 1.25%    | 59.52%    | 48.29%          | 60.91%     |
| 2012     | 335   | -5.09%      | 3.72%             | -8.81%        | -4.20%       | -0.89%   | 45.37%    | 27.49%          | 43.35%     |
| 2013     | 360   | 6.10%       | 1.72%             | 4.38%         | 9.06%        | -2.97%   | 39.72%    | 28.73%          | 37.26%     |
| 2014     | 485   | -15.80%     | -7.02%            | -8.79%        | -16.93%      | 1.13%    | 61.86%    | 47.37%          | 61.06%     |
| 2015     | 459   | -21.22%     | -9.45%            | -11.78%       | -18.84%      | -2.38%   | 68.85%    | 56.17%          | 66.03%     |
| 2016     | 350   | -14.66%     | 2.15%             | -16.80%       | -8.13%       | -6.52%   | 52.00%    | 30.43%          | 49.13%     |
| 2017     | 433   | -12.36%     | -1.39%            | -10.97%       | -7.29%       | -5.07%   | 54.27%    | 40.54%          | 51.86%     |
| 2018     | 467   | -21.39%     | -9.90%            | -11.49%       | -22.87%      | 1.47%    | 68.09%    | 53.76%          | 68.83%     |
| 2019     | 443   | -2.18%      | -9.73%            | 7.55%         | -7.57%       | 5.39%    | 57.34%    | 55.97%          | 63.70%     |
| 2020     | 602   | 20.40%      | 33.15%            | -12.75%       | 67.23%       | -46.83%  | 42.03%    | 22.31%          | 30.30%     |
| 2021     | 1338  | -31.25%     | -16.35%           | -14.90%       | -26.30%      | -4.95%   | 80.64%    | 66.45%          | 73.45%     |
| 2022     | 888   | -14.80%     | -11.56%           | -3.24%        | -21.18%      | 6.38%    | 53.38%    | 58.37%          | 69.43%     |
| 2023     | 571   | -35.56%     | -17.92%           | -17.64%       | -37.69%      | 2.13%    | 54.82%    | 46.09%          | 64.55%     |
| 2024     | 501   | -28.68%     | -10.68%           | -18.00%       | -20.23%      | -8.45%   | 62.67%    | 53.22%          | 67.66%     |
| 2025     | 405   | -15.96%     | 10.29%            | -26.25%       | -1.20%       | -14.76%  | 55.56%    | 40.92%          | 56.74%     |
| all buys | 14407 | -8.52%      | -0.84%            | -7.69%        | -4.64%       | -3.89%   | 55.53%    | 46.04%          | 55.93%     |

## Coverage & diagnostics

- rebalance months: 260; months with **no** qualifying candidate: 0; with fewer than top_k=10000 candidates: 260; with no purchase: 0
- mean stocks in the point-in-time cross-section: 4063.3 (min 3639)
- mean after the per-model min_score floor: 4063.3 (min 3639)
- mean after the column filters: 4063.3 (min 3639)
- mean after the investability filter: 3244.4 (min 2912)
- mean with a tradable quote: 3164.5 (min 2860)
- holdings sold because they fell below the selling line (10000): 11547
- turnover: 9% of the portfolio sold a year, mean over the run; cash held: 0.0% of the portfolio, mean over the valuation dates
- forced delisting liquidations: 613 (final-print convention, sell cost applied)

## Assumptions (all of them)

- Execution at the trade date's total-return adjusted close (dividends implicitly reinvested), fractional shares, no market impact beyond the flat per-side cost.
- No taxes on dividends, sales or delistings, for either leg: a book held to the horizon and the benchmark are taxed alike in practice, a selling rule is not (decision 84).
- The benchmark is the bare index: no expense ratio is charged, which flatters it against a fund by roughly its expense ratio compounded over the window.
- Candidates need a print within 3 day(s) of the trade date; positions silent for 30+ days are liquidated at their final print (the upstream delisting convention).
- Signals use each stock's latest completed-quarter median-kind snapshot, at most 200 days old — up to a quarter-plus staler than a live inference run, and ranked within the snapshot's own quarter rather than the trade date's cross-section.
- Trade years inside a bundle's walk-forward folds use that year's fold model (trained purged/embargoed on years before it). Years past the last fold are served by **simulated year-end deployment refits**: the same config refit on every row whose label window was fully observable by Jan 1 of the trade year (+45d settlement lag) — data/manual.md §4 rule 7 applied point-in-time; no split tags are read and no test set exists (see the refit appendix).
- Those later trade years — and all valuation past the last fold — overlap the sealed holdout era. That is what a live simulation requires, but it makes this segment selection-toxic: results there are context; feeding them back into model or strategy selection erodes the holdout.

## Provenance

- backtest configurations tried against dataset `1.5.1`: 6 (this one included; every run is logged, failures too)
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

- equity_curve: `reports/backtest/bt89_b1_floor_equal_317e1eb2672ab2d5_equity.csv`
- trades: `reports/backtest/bt89_b1_floor_equal_317e1eb2672ab2d5_trades.csv`
- rebalances: `reports/backtest/bt89_b1_floor_equal_317e1eb2672ab2d5_rebalances.csv`
- equity_plot: `reports/backtest/bt89_b1_floor_equal_317e1eb2672ab2d5_equity.png`
