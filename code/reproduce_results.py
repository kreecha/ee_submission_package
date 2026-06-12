"""
reproduce_results.py
--------------------
Replication command file for:

  "Cross-Market Arbitrage in Japanese Electricity Markets:
   A Hybrid Machine Learning Approach with Live Revenue Validation"

Reads the slot-level net-of-fee profit-and-loss records
(strategy_performance_30_05_2026.csv) and reproduces the reported
performance metrics for every strategy and region:

  * Total profit (JPY)
  * Maximum drawdown (relative, on the portfolio value curve)
  * Calmar ratio   = annualised return / |max drawdown|
  * Sharpe ratio   (slot-level, annualised)

Conventions (identical to the paper):
  * Starting capital: JPY 40,000,000 per region.
  * Portfolio value curve: starting capital + cumulative slot P&L.
  * Annualised return: geometric, (final/start)^(period/n) - 1,
    with period = 48 * 365 settlement slots per year.
  * Max drawdown: min over t of (curve_t / running_peak_t - 1).
  * Sharpe: mean/std of slot P&L, annualised by sqrt(48 * 365).
  * Cross-region values: arithmetic mean of the three regional values.

Usage:
    python reproduce_results.py [path/to/strategy_performance_30_05_2026.csv]

Requires: pandas, numpy.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

CSV_DEFAULT = r"C:\Users\Kreecha pup\OneDrive\Desktop\paper_ee_latex\artifacts_30052026\strategy_performance_30_05_2026.csv"
STARTING_CAPITAL = 40_000_000          # JPY, per region
SLOTS_PER_YEAR = 48 * 365              # 30-minute settlement slots
REGIONS = ["TK", "KS", "CG"]
# Strategies reported in the paper. The data file also contains an "EMS"
# series (the forecaster embedded in KABU, shown for transparency); it is
# not a standalone strategy in the paper, so it is excluded here.
STRATEGIES = ["ROLLING", "KABU", "PRISM"]


def metrics(slot_pnl: np.ndarray) -> dict:
    """Compute all reported metrics from a chronologically ordered
    slot-level P&L vector for one strategy in one region."""
    n = len(slot_pnl)
    curve = STARTING_CAPITAL + np.cumsum(slot_pnl)

    ann_return = (curve[-1] / STARTING_CAPITAL) ** (SLOTS_PER_YEAR / n) - 1.0
    running_peak = np.maximum.accumulate(curve)
    max_dd = (curve / running_peak - 1.0).min()          # <= 0, relative

    calmar = ann_return / abs(max_dd) if max_dd < 0 else np.nan
    sharpe = (slot_pnl.mean() / slot_pnl.std(ddof=1)) * np.sqrt(SLOTS_PER_YEAR)

    return {
        "Total profit (JPY)": slot_pnl.sum(),
        "Max drawdown (%)": 100.0 * max_dd,
        "Calmar ratio": calmar,
        "Sharpe ratio": sharpe,
    }


def main() -> None:
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(CSV_DEFAULT)
    if not csv_path.is_file():
        sys.exit(f"Input file not found: {csv_path}")

    df = pd.read_csv(csv_path, parse_dates=["datetime"])

    rows = []
    for region in REGIONS:
        for strat in STRATEGIES:
            g = df[(df.region == region) & (df.strategy == strat)]
            if g.empty:
                continue
            g = g.sort_values("datetime")
            m = metrics(g.slot_pnl.to_numpy())
            rows.append({"Region": region, "Strategy": strat, **m})

    table = pd.DataFrame(rows)

    # Cross-region block: arithmetic mean of regional values per strategy.
    avg = (table.drop(columns="Region")
                .groupby("Strategy", sort=False).mean()
                .reset_index())
    avg.insert(0, "Region", "AVERAGE")
    table = pd.concat([table, avg], ignore_index=True)

    pd.set_option("display.float_format", lambda x: f"{x:,.2f}")
    print(f"\nInput: {csv_path}")
    print(f"Starting capital per region: JPY {STARTING_CAPITAL:,}")
    print(f"Annualisation period: {SLOTS_PER_YEAR} slots/year\n")
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()