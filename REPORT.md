# Empirical Quantitative Assessment Report — 8-Module & 8-Pillar QSS Edition

This report summarizes the current architecture and quantitative evaluation methodology of the **Antigravity Quant Risk Terminal** across all **8 Indian NSE Equity Sectors (78 constituent stocks)**.

For beginner-to-advanced concept explanations with worked ₹ INR examples, see [Concept_Learning_Guide.pdf](docs/Concept_Learning_Guide.pdf).  
For system internals and data flow diagrams, see [Project_Architecture_Workflow.pdf](docs/Project_Architecture_Workflow.pdf).

---

## 1. Universe & Data Coverage

- **Total Sectors:** 8 (`Banking`, `IT`, `Pharmaceuticals`, `Automobile`, `FMCG`, `Energy`, `Metals`, `Financial Services`)
- **Total Constituent Stocks:** 78 NSE equities (`*.NS`)
- **Benchmarks:** Sectoral NIFTY indices + overarching **NIFTY 50 (`^NSEI`)**
- **Data Window:** Rolling 2-year daily OHLCV (`Open`, `High`, `Low`, `Close`, `Volume`) refreshed via `python update_market_data.py`
- **Risk-Free Rate Proxy:** `6.50%` annualized (configurable dynamically in CLI via `--rf` and in the dashboard header)

---

## 2. Evaluation Framework (8 Modules)

1. **Return Performance Analysis:** Multi-horizon returns (`1D`, `1M`, `3M`, `6M`, `1Y`), Cumulative Return, CAGR, Annualized Mean Return, and Excess Return vs. NIFTY 50 & Sector Index.
2. **Risk-Adjusted Performance Analysis:** Sharpe, Sortino, Calmar, Treynor, Information Ratio, and Omega Ratio.
3. **Downside Risk Analysis:** Parametric VaR (95%), Historical VaR (95% & 99%), CVaR / Expected Shortfall (95%), Maximum Drawdown, Ulcer Index, and Downside Semi-Deviation.
4. **Volatility Analysis:** Historical Annualized Volatility, Parkinson High-Low Range Volatility, GJR-GARCH(1,1,1) parameters ($\alpha$, $\beta$, $\gamma$, Persistence $P$), Shock Half-Life, and 1D/5D/21D Volatility Forecasts.
5. **Market Sensitivity Analysis:** Market Beta ($\beta_{\text{NIFTY}}$), Sector Beta, Correlation, Jensen's Alpha ($\alpha$), Upside/Downside Capture Ratios (%), Capture Spread, and Bull/Bear Beta.
6. **Stability & Consistency Analysis:** Daily & Monthly Win Rates (%), Rolling 63-Day Return Consistency (%), Rolling Sharpe Std, Skewness, Excess Kurtosis, Hurst Exponent, and Gain-to-Pain Ratio.
7. **Liquidity & Trading Activity Analysis:** 20D/63D ADV, Average Daily Turnover (₹ Cr), Relative Volume Ratio (RVOL 5D/63D), Amihud Illiquidity Ratio, Volume CV, and High-Low Spread Proxy (%).
8. **Systematic & Idiosyncratic Risk Analysis:** CAPM $R^2$, Systematic Volatility ($\beta\sigma_m$), Idiosyncratic Volatility ($\sigma_\epsilon$), Variance Decomposition (%), and Diebold-Yilmaz (2012) Generalized FEVD Spillover Matrix & Sector SSI (%).

---

## 3. 8-Pillar Quantitative Security Scoring (QSS)

Each constituent stock is Z-scored cross-sectionally within its sector across all 8 evaluation modules and combined using institutional default weights (adjustable via live sliders in `dashboard.html`):

- Return Performance: **15%**
- Risk-Adjusted Performance: **20%**
- Downside Risk Protection: **15%**
- Volatility Resilience: **10%**
- Market Sensitivity: **15%**
- Stability & Consistency: **10%**
- Liquidity & Trading Activity: **10%**
- Idiosyncratic Independence: **5%**

Composite Z-scores map to a **0–100 QSS Score** (`clip(50 + 18 × Z, 5, 99)`) and 5 Conviction Tiers (*Tier 1: Strong Conviction* to *Tier 5: High Tail Risk / Avoid*).

---

## 4. Verification Summary

- `python update_market_data.py`: Refreshes all 87 tickers across 8 sectors into `market_data.json` and `sectors_config.json`.
- `python terminal.py --sector Banking --module all`: Verified exit code `0` with formatted tables for Modules 1–8, 8-Pillar QSS, and Consolidated Assessment.
- `python -m unittest test_quant_engine.py -v`: All **4/4** test suites pass (`test_module1_to_8_evaluation`, `test_indian_sectors_taxonomy`, `test_sector_pipeline_and_assessment`, `test_fallbacks_and_resilience`).
- `dashboard.html`: Verified zero external CDN dependencies and `0` console errors across both workspaces (`Overview & QSS Scorecard` and `8-Module Evaluation Lab`).
