# Antigravity Quant Risk Terminal — 8-Module & 8-Pillar QSS Edition

[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.14-blue.svg)](https://www.python.org/)
[![Exchange](https://img.shields.io/badge/Exchange-NSE%20India%20%7C%20NIFTY%2050-orange.svg)](https://www.nseindia.com/)
[![Dashboard](https://img.shields.io/badge/Dashboard-Zero--Dependency%20HTML5%20%2B%20SVG-00f2fe.svg)](dashboard.html)
[![Econometrics](https://img.shields.io/badge/Econometrics-8%20Modules%20%7C%208--Pillar%20QSS%20%7C%20GJR--GARCH%20%7C%20FEVD-purple.svg)]()

An empirical quantitative risk terminal and multi-factor equity evaluation engine covering **8 major Indian NSE sectors (78 stocks + 8 sectoral indices + NIFTY 50 `^NSEI`)** using multi-year daily **OHLCV** (`Open`, `High`, `Low`, `Close`, `Volume`) data.

---

## Documentation & Learning Books (PDF + LaTeX)

All documentation books live in [`docs/`](docs/) as both **compiled PDFs** and **Overleaf-ready `.tex` LaTeX source files**:

| Document | PDF | LaTeX Source | Contents |
| :--- | :--- | :--- | :--- |
| **Concept Learning Guide** | [Concept_Learning_Guide.pdf](docs/Concept_Learning_Guide.pdf) | [Concept_Learning_Guide.tex](docs/Concept_Learning_Guide.tex) | Beginner-to-institutional guide covering core finance basics (stocks, indices, mutual funds, ETFs, NAV, return, risk, compounding) and every concept/formula in Modules 1–8 & 8-Pillar QSS with small ₹ INR examples and real NSE data. |
| **Project Architecture & Workflow** | [Project_Architecture_Workflow.pdf](docs/Project_Architecture_Workflow.pdf) | [Project_Architecture_Workflow.tex](docs/Project_Architecture_Workflow.tex) | End-to-end system architecture, OHLCV ingestion & synthetic fallback pipeline, file-by-file internals, JSON telemetry schemas, CLI & zero-dependency dashboard workflow, and test/deployment guide. |

---

## Supported Indian Equity Sectors (78 NSE Equities)

| Sector / Industry | Sectoral Index | Count | Key NSE Constituent Equities |
| :--- | :--- | :---: | :--- |
| **Banking** | `^NSEBANK` (NIFTY BANK) | 12 | HDFCBANK, ICICIBANK, SBIN, KOTAKBANK, AXISBANK, INDUSINDBK, BANKBARODA, PNB, FEDERALBNK, IDFCFIRSTB, AUBANK, BANDHANBNK |
| **IT** | `^CNXIT` (NIFTY IT) | 10 | TCS, INFY, HCLTECH, WIPRO, LTIM, TECHM, PERSISTENT, COFORGE, MPHASIS, LTTS |
| **Pharmaceuticals** | `^CNXPHARMA` (NIFTY PHARMA) | 10 | SUNPHARMA, DRREDDY, CIPLA, DIVISLAB, LUPIN, TORNTPHARM, ZYDUSLIFE, MANKIND, AUROPHARMA, ALKEM |
| **Automobile** | `^CNXAUTO` (NIFTY AUTO) | 10 | TATAMOTORS, M&M, MARUTI, BAJAJ-AUTO, EICHERMOT, TVSMOTOR, HEROMOTOCO, BHARATFORG, ASHOKLEY, APOLLOTYRE |
| **FMCG** | `^CNXFMCG` (NIFTY FMCG) | 10 | ITC, HINDUNILVR, NESTLEIND, BRITANNIA, TATACONSUM, GODREJCP, DABUR, MARICO, COLPAL, VBL |
| **Energy** | `^CNXENERGY` (NIFTY ENERGY) | 10 | RELIANCE, ONGC, NTPC, POWERGRID, COALINDIA, BPCL, IOC, GAIL, TATAPOWER, ADANIGREEN |
| **Metals** | `^CNXMETAL` (NIFTY METAL) | 8 | TATASTEEL, JSWSTEEL, HINDALCO, VEDL, JINDALSTEL, NMDC, SAIL, NATIONALUM |
| **Financial Services** | `NIFTY_FIN_SERVICE.NS` | 8 | BAJFINANCE, BAJAJFINSV, HDFCLIFE, SBILIFE, ICICIPRULI, MUTHOOTFIN, SHRIRAMFIN, CHOLAFIN |
| **Market Benchmark** | **`^NSEI` (NIFTY 50)** | — | Overarching Indian equity market benchmark for beta, alpha, capture, and $R^2$ |

---

## 8-Module Quantitative Evaluation Framework

| Module | Function (`quant_engine.py`) | Core Quantitative Metrics | Dashboard Visualizations (SVG) |
| :--- | :--- | :--- | :--- |
| **1. Return Performance** | `compute_module1_return_performance` | 1D, 1M, 3M, 6M, 1Y returns, Cumulative Return, CAGR, Ann Mean Return, Excess vs. NIFTY 50 & Sector Index | Cumulative Normalized Trajectory (Stock vs Sector vs NIFTY) + Multi-Horizon Return Bars |
| **2. Risk-Adjusted Performance** | `compute_module2_risk_adjusted` | Sharpe, Sortino, Calmar, Treynor, Information Ratio, Omega Ratio | Risk-Return Efficiency Frontier Scatter + Sharpe Comparison Bars |
| **3. Downside Risk** | `compute_module3_downside_risk` | Parametric VaR (95%), Historical VaR (95% & 99%), CVaR (95%), Max Drawdown, Ulcer Index, Downside Semi-Dev | Underwater Drawdown Curve + VaR vs. CVaR Tail Loss Bars |
| **4. Volatility** | `compute_module4_volatility_analysis` | Historical Ann Vol, Parkinson High-Low Range Vol, GJR-GARCH(1,1,1) ($\alpha, \beta, \gamma$, Persistence $P$), Shock Half-Life, 1D/5D/21D Forecasts | Conditional GJR-GARCH Volatility Regime Curve + Persistence & Leverage Bars |
| **5. Market Sensitivity** | `compute_module5_market_sensitivity` | Market Beta ($\beta_{\text{NIFTY}}$), Sector Beta, Corr, Jensen's Alpha, Upside/Downside Capture %, Capture Spread, Bull/Bear Beta | Upside vs. Downside Capture Quadrant Scatter + Market Beta Exposure Bars |
| **6. Stability & Consistency** | `compute_module6_stability_consistency` | Daily/Monthly Win Rate %, Rolling 63D Consistency %, Rolling Sharpe Std, Skewness, Excess Kurtosis, Hurst Exponent, Gain-to-Pain | Rolling 63D Return Trajectory + Consistency Score Bars |
| **7. Liquidity & Trading Activity** | `compute_module7_liquidity_activity` | 20D/63D ADV, Avg Daily Turnover (₹ Cr), RVOL (5D/63D), Amihud Illiquidity Ratio, Volume CV, High-Low Spread Proxy % | Liquidity Depth (Log Turnover) vs. Amihud Scatter + 20D RVOL Bars |
| **8. Systematic & Idiosyncratic Risk** | `compute_module8_systematic_idiosyncratic` | Market $R^2$, Systematic Vol, Idiosyncratic Vol, Variance Split (%), Diebold-Yilmaz FEVD To/From/Net & Sector SSI (%) | 100% Stacked Variance Decomposition Bars + FEVD Directional Spillover & Heatmap Matrix |

---

## 8-Pillar Quantitative Security Scoring (QSS)

`compute_qss_8pillar()` cross-sectionally Z-scores all 8 evaluation pillars and combines them into both a **composite Z-score** and an intuitive **0–100 QSS Score** (`50 + 18 × Z`, clipped to `[5, 99]`):

| Pillar | Default Weight | Underlying Metrics |
| :--- | :---: | :--- |
| **1. Return Performance** | `15%` | 60% CAGR + 40% 3M Momentum |
| **2. Risk-Adjusted Performance** | `20%` | 50% Sharpe + 30% Sortino + 20% Calmar |
| **3. Downside Risk Protection** | `15%` | Lower CVaR (95%) & Lower \|Max Drawdown\| |
| **4. Volatility Resilience** | `10%` | Lower GJR-GARCH Persistence & Lower Historical Vol |
| **5. Market Sensitivity** | `15%` | 60% Jensen's Alpha + 40% Capture Spread |
| **6. Stability & Consistency** | `10%` | Higher 63D Consistency & Lower Rolling Sharpe Std |
| **7. Liquidity & Trading Activity** | `10%` | Higher log(1 + Turnover ₹ Cr) & Lower Amihud Illiquidity |
| **8. Idiosyncratic Independence** | `5%` | Higher Idiosyncratic Share % & Lower FEVD From-Others |

The dashboard includes **live interactive sliders** for all 8 pillar weights so you can dynamically re-rank every stock in real time.

---

## Project Structure

```text
antigravity-quant-risk-terminal/
├── indian_markets.py          # 8-sector NSE taxonomy + OHLCV ingestion & synthetic fallback
├── quant_engine.py            # 8 evaluation modules, GJR-GARCH/VAR NumPy fallbacks & 8-pillar QSS
├── update_market_data.py      # Batch 2Y OHLCV fetcher & JSON telemetry exporter
├── terminal.py                # Interactive CLI (--sector, --module 1..8|qss|all, --rf)
├── dashboard.html             # Standalone zero-dependency HTML5/JS/SVG dashboard
├── App.jsx                    # Synchronized React component mirror
├── launch_dashboard.py        # Local HTTP server launcher (http://localhost:8000/dashboard.html)
├── run_dashboard.bat          # Windows one-click launcher
├── market_data.json           # Live/EOD OHLCV quote snapshots for all 87 tickers
├── sectors_config.json        # Precomputed 8-module metrics, FEVD matrices & curves
├── test_quant_engine.py       # Unit & integration test suite
├── ARCHITECTURE.md            # Technical architecture overview
├── REPORT.md                  # Empirical 8-module summary report
└── docs/
    ├── Concept_Learning_Guide.pdf
    ├── Concept_Learning_Guide.tex
    ├── Project_Architecture_Workflow.pdf
    ├── Project_Architecture_Workflow.tex
    └── generate_docs.py       # Reproducible PDF & diagram generator (matplotlib + fpdf)
```

---

## Quick Start

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Refresh 2-year OHLCV data & compute all 8 modules + 8-pillar QSS
python update_market_data.py

# 3. Launch the interactive dashboard (or double-click run_dashboard.bat on Windows)
python launch_dashboard.py

# 4. Run CLI evaluation for any sector / module
python terminal.py --sector Banking --module all
python terminal.py --sector IT --module qss
python terminal.py --sector Pharma --module 7

# 5. Run automated tests
python -m unittest test_quant_engine.py -v
```

---

## License

MIT License.
