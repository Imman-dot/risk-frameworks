# ==============================
# Risk Frameworks: VaR & Stress
# ==============================
# Usage (after installing deps):
#   pip install pandas numpy matplotlib yfinance openpyxl
#   python3 risk-frameworks.py
#
# Notes:
# - If you can't download from Yahoo, set USE_YFINANCE=False and load a CSV.
# - CSV must have a 'Date' column and a 'Close' column of the GBP/USD rate.

import os
import math
from datetime import datetime
from typing import Dict, Tuple

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

try:
    import yfinance as yf
    USE_YFINANCE = True
except ImportError:
    USE_YFINANCE = False


# ------------------------------
# 1) CONFIGURATION (edit freely)
# ------------------------------
TICKER = "GBPUSD=X"            # Yahoo Finance symbol for GBP/USD
START = "2015-01-01"           # download start date
END = None                     # None = today

PORTFOLIO_VALUE = 1_000_000.0  # notional exposure (same units as returns)
EXPOSURE_SIGN = +1             # +1 = long GBPUSD (profit if GBP rises), -1 = short GBPUSD
ALPHAS = [0.95, 0.99]          # VaR confidence levels

# Stress scenarios as %-returns to apply directly to P&L
STRESS_SCENARIOS = {
    "Shock: GBPUSD -10%": -0.10,
    "Shock: GBPUSD +15%": +0.15,
}

# Optional: output files
OUTPUT_DIR = "risk_outputs"
EXCEL_PATH = os.path.join(OUTPUT_DIR, "risk_summary.xlsx")
RETURNS_PLOT = os.path.join(OUTPUT_DIR, "returns_histogram.png")
STRESS_PLOT = os.path.join(OUTPUT_DIR, "stress_bars.png")


# --------------------------------
# 2) DATA LOADING & PREPARATION
# --------------------------------
def load_gbpusd_prices(ticker: str, start: str, end: str = None) -> pd.Series:
    """
    Returns a daily price series named 'Price'.
    If yfinance is unavailable, looks for 'gbpusd.csv' with Date, Close.
    """
    if USE_YFINANCE:
        data = yf.download(ticker, start=start, end=end, progress=False, auto_adjust=True)
        if data.empty:
            raise ValueError("Downloaded data is empty. Check ticker or connection.")
        col = "Adj Close" if "Adj Close" in data.columns else "Close"
        s = data[col].dropna()

        # If a DataFrame slipped through (e.g., due to column structure), squeeze to Series
        if isinstance(s, pd.DataFrame):
            # take the first column if multiple, or squeeze if single-column frame
            if s.shape[1] == 1:
                s = s.iloc[:, 0]
            else:
                # if multiple columns (unexpected for single ticker), pick the first non-null col
                s = s.ffill(axis=1).iloc[:, 0]

        s.name = "Price"
        return s
    else:
        csv_path = "gbpusd.csv"
        if not os.path.exists(csv_path):
            raise FileNotFoundError("yfinance not installed and 'gbpusd.csv' not found.")
        df = pd.read_csv(csv_path, parse_dates=["Date"])
        s = df.set_index("Date")["Close"].astype(float).sort_index()
        s.name = "Price"
        return s



# --------------------------------
# 2.5) LOG RETURNS CALCULATION
# --------------------------------
def compute_log_returns(price: pd.Series) -> pd.Series:
    """
    Compute daily log returns from a price series.
    """
    return np.log(price / price.shift(1)).dropna().rename("LogReturn")

# --------------------------------
# 3) VAR & ES (HISTORICAL METHOD)
# --------------------------------
def historical_var_es(
    effective_returns: pd.Series,
    alpha: float
) -> Tuple[float, float]:
    """
    Historical 1-day VaR and Expected Shortfall (ES, aka CVaR) for a given alpha.
    - effective_returns should reflect position sign (EXPOSURE_SIGN * raw returns).
    - Returns VaR and ES as *return percentages* (e.g., -0.023 = -2.3%).
    """
    # VaR at level alpha is the (1 - alpha) quantile of the return distribution
    var_cut = np.quantile(effective_returns, 1 - alpha)

    # ES is the average of returns that are <= VaR cutoff
    tail = effective_returns[effective_returns <= var_cut]
    if len(tail) == 0:
        es = var_cut
    else:
        es = tail.mean()

    return float(var_cut), float(es)


# --------------------------------
# 4) STRESS TESTING
# --------------------------------
def run_stress_tests(
    shocks: Dict[str, float],
    portfolio_value: float
) -> pd.Series:
    """
    Apply percentage shocks directly to portfolio value to get P&L.
    Returns a Series of money P&L (e.g., -100000 for -10% on £1M).
    """
    pnl = {name: portfolio_value * shock for name, shock in shocks.items()}
    return pd.Series(pnl, name="StressPnL")


# --------------------------------
# 5) MAIN WORKFLOW
# --------------------------------
def main():
    # Ensure output dir exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Load data & compute returns
    price = load_gbpusd_prices(TICKER, START, END)
    rets = compute_log_returns(price)

    # Adjust returns for position sign (long/short)
    eff_rets = (EXPOSURE_SIGN * rets).rename("EffectiveReturn")

    # Compute VaR/ES at each alpha
    var_rows = []
    for a in ALPHAS:
        var_ret, es_ret = historical_var_es(eff_rets, a)
        var_money = PORTFOLIO_VALUE * var_ret
        es_money = PORTFOLIO_VALUE * es_ret
        var_rows.append({
            "Confidence": a,
            "VaR_return": var_ret,
            "ES_return": es_ret,
            "VaR_money": var_money,
            "ES_money": es_money
        })
    var_df = pd.DataFrame(var_rows)

    # Stress tests
    stress_series = run_stress_tests(STRESS_SCENARIOS, PORTFOLIO_VALUE)

    # Optional: add a historical-worst-day "stress"
    worst_day_ret = eff_rets.min()  # most negative effective return (worst loss)
    stress_series.loc["Historical worst (1-day)"] = PORTFOLIO_VALUE * worst_day_ret

    # Make a concise summary table
    summary = pd.DataFrame({
        "Metric": [
            "Portfolio value",
            *[f"VaR {int(a*100)}% (money)" for a in ALPHAS],
            *[f"ES {int(a*100)}% (money)" for a in ALPHAS],
        ],
        "Value": [
            PORTFOLIO_VALUE,
            *[x for x in var_df["VaR_money"]],
            *[x for x in var_df["ES_money"]],
        ],
    })

    # ------------------
    # Plots (matplotlib)
    # ------------------
    # 1) Returns histogram with VaR lines
    plt.figure(figsize=(9, 5))
    plt.hist(eff_rets, bins=80)
    for a, var_r in zip(var_df["Confidence"], var_df["VaR_return"]):
        plt.axvline(var_r, linestyle="--", linewidth=2, label=f"VaR {int(a*100)}%")
    plt.title("Effective Daily Log Returns (with VaR cutoffs)")
    plt.xlabel("Return")
    plt.ylabel("Frequency")
    plt.legend()
    plt.tight_layout()
    plt.savefig(RETURNS_PLOT, dpi=150)
    plt.close()

    # 2) Stress test bar chart
    plt.figure(figsize=(8, 4.5))
    stress_series.sort_values().plot(kind="bar")
    plt.title("Stress Test P&L (money)")
    plt.ylabel("P&L")
    plt.tight_layout()
    plt.savefig(STRESS_PLOT, dpi=150)
    plt.close()

    # ------------------
    # Export to Excel
    # ------------------
    with pd.ExcelWriter(EXCEL_PATH, engine="openpyxl") as xw:
        price.to_frame().to_excel(xw, sheet_name="Prices")
        rets.to_frame().to_excel(xw, sheet_name="RawReturns")
        eff_rets.to_frame().to_excel(xw, sheet_name="EffectiveReturns")
        var_df.to_excel(xw, sheet_name="VaR_ES", index=False)
        stress_series.to_frame().to_excel(xw, sheet_name="StressTests")
        summary.to_excel(xw, sheet_name="Summary", index=False)

    # Console prints so you see results immediately
    print("\n=== SUMMARY ===")
    print(summary.to_string(index=False))
    print("\n=== VaR / ES (return & money) ===")
    print(var_df.to_string(index=False))
    print("\n=== STRESS TESTS (money P&L) ===")
    print(stress_series.to_string())


if __name__ == "__main__":
    main()

