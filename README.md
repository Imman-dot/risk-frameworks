# Risk Frameworks: Value-at-Risk & Stress Testing

This project demonstrates how banks and hedge funds measure and manage risk.  
It uses Python to calculate **historical Value-at-Risk (VaR)** and **Expected Shortfall (ES)** for a £1 million GBP/USD portfolio, and applies **stress testing** to simulate extreme market events.

---

## 📊 Key Results
- **95% 1-day VaR:** –£9,272  
- **99% 1-day VaR:** –£14,508  
- **95% Expected Shortfall:** –£13,270  
- **99% Expected Shortfall:** –£21,728  
- **Stress Scenarios:**  
  - –10% GBP/USD shock → –£100,000  
  - +15% GBP/USD shock → +£150,000  
  - Historical worst 1-day → –£79,000  

---

## 📈 Visuals

**Returns distribution with VaR cutoffs**  
<img src="risk_outputs/returns_histogram.png" width="600">

**Stress test portfolio losses/gains**  
<img src="risk_outputs/stress_bars.png" width="600">

---

## 📑 Deliverables
- `risk-frameworks.py` → Python script with full workflow.  
- `risk_outputs/risk_summary.xlsx` → Excel workbook (prices, returns, VaR/ES, stress tests, summary).  
- `risk_outputs/GBPUSD_Risk_Report.pdf` → 1-page client-style report.  
- PNG plots for quick risk visualization.

---

## ⚒️ Tools Used
- Python (`pandas`, `numpy`, `matplotlib`, `yfinance`)  
- Excel (export via `openpyxl`)  
- Risk concepts: Historical VaR, Expected Shortfall, Stress Testing  

---

# GBP/USD Portfolio Risk Report  

**Portfolio Value:** £1,000,000  
**Date Range:** January 2015 – August 2025  

This report provides an assessment of the risk profile for a £1 million long position in GBP/USD. The analysis uses Value-at-Risk (VaR) and Expected Shortfall (ES) to quantify potential losses under normal market conditions, and stress testing to measure the impact of extreme market moves.  

Daily GBP/USD rates were collected from January 2015 onwards and converted into log returns. The one-day 95 percent and 99 percent historical VaR were calculated, alongside Expected Shortfall to capture average losses in the tail of the distribution. Stress scenarios were also applied, including a hypothetical ten percent fall in GBP/USD, a fifteen percent rise, and the worst one-day move observed in the data.  

The results show that at the 95 percent confidence level, the portfolio is expected to lose no more than approximately £9,300 in a single day. At the 99 percent level, the potential daily loss increases to around £14,500. Expected Shortfall offers a more conservative estimate, with average losses of roughly £13,300 and £21,700 in the worst five percent and one percent of days, respectively.  

Stress tests reveal the extent of risk during extreme events. A ten percent overnight drop in GBP/USD would result in a loss of about £100,000, while a fifteen percent increase would bring a profit of £150,000. The most severe single-day movement in the historical data was nearly a loss of £80,000.  

These findings indicate that although typical daily losses are fairly contained, tail events have the potential for significantly larger drawdowns. Position sizing, hedging strategies, and adequate capital buffers are crucial to maintaining resilience both in normal market conditions and during times of extreme volatility.  

---
