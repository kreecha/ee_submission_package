Replication Package
===================
Cross-Market Arbitrage in Japanese Electricity Markets:
A Hybrid Machine Learning Approach with Live Revenue Validation

Contents
--------
latex/  Full LaTeX source of the manuscript and figures.
data/   2025 input datasets for the Tokyo (TK), Kansai (KS) and
        Chugoku (CG) regions, constructed from publicly available
        JEPX day-ahead and imbalance prices (https://www.jepx.jp)
        and Japan Meteorological Agency temperature records, plus
        customer demand and bidding volumes, and slot-level
        net-of-fee profit-and-loss records for all strategies.
code/   reproduce_results.py - recomputes every reported performance
        metric (total profit, maximum drawdown, Calmar and Sharpe
        ratios, per region and cross-region averages) from the
        slot-level P&L records.

Usage
-----
    python code/reproduce_results.py data/strategy_performance_30_05_2026.csv

Requires Python 3.9+ with pandas and numpy.

Conventions: starting capital JPY 40,000,000 per region; geometric
annualised return at 48 x 365 settlement slots per year; relative
maximum drawdown on the portfolio value curve; cross-region values
are arithmetic means of the three regional values.

Note on the EMS series
----------------------
The P&L data file additionally contains an 'EMS' series. EMS is the
forecaster embedded in KABU, not a standalone strategy in the paper;
its series is included for transparency only and is excluded from
reproduce_results.py output. In the Tokyo region the KABU and EMS
series are identical: the NEAR_MISS uncertainty gate did not alter
any EMS decisions there during the evaluation period. This is
expected behaviour of the strategy configuration, not a data error.

Code availability
-----------------
The implementation code of the trading strategies is commercially
confidential and cannot be released under the data governance policy
of Banpu Public Company Limited. The methodology sections of the
paper specify all models in sufficient detail to permit independent
re-implementation, and all reported figures can be verified with the
included script and data.
