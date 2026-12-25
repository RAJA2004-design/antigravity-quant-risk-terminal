# System Architecture — Antigravity Quant Risk Terminal (8-Module & QSS Edition)

For the full illustrated document with architecture diagrams, see [Project_Architecture_Workflow.pdf](docs/Project_Architecture_Workflow.pdf) (LaTeX source: [Project_Architecture_Workflow.tex](docs/Project_Architecture_Workflow.tex)).

---

## 1. High-Level Pipeline

```text
Yahoo Finance (yfinance, 2Y OHLCV)
            │
            ▼
indian_markets.py ──► Per-ticker factor-aligned synthetic OHLCV fallback
            │         (ensures all 78 stocks + 8 sector indices + ^NSEI exist)
            ▼
quant_engine.py
  ├── Module 1: Return Performance (1D/1M/3M/6M/1Y, CAGR, Excess vs NIFTY/Sector)
  ├── Module 2: Risk-Adjusted Performance (Sharpe, Sortino, Calmar, Treynor, IR, Omega)
  ├── Module 3: Downside Risk (VaR 95%/99%, CVaR 95%, MaxDD, Ulcer, Semi-Dev)
  ├── Module 4: Volatility (Hist Vol, Parkinson HL Vol, GJR-GARCH + NumPy fallback)
  ├── Module 5: Market Sensitivity (Beta, Jensen Alpha, Up/Down Capture, Bull/Bear Beta)
  ├── Module 6: Stability & Consistency (Win Rates, 63D Consistency, Hurst, Gain/Pain)
  ├── Module 7: Liquidity & Trading Activity (ADV, Turnover Cr, RVOL, Amihud, HL Spread)
  ├── Module 8: Systematic & Idiosyncratic Risk (CAPM R², Sys/Idio Vol, Diebold-Yilmaz FEVD)
  ├── 8-Pillar QSS Scoring (cross-sectional Z-score + 0–100 score + Tier 1–5)
  └── Consolidated Industry Assessment (OVERWEIGHT / NEUTRAL / UNDERWEIGHT)
            │
            ├──► terminal.py            (CLI: --sector, --module 1..8|qss|all, --rf)
            └──► update_market_data.py  (Exports market_data.json & sectors_config.json)
                          │
                          ▼
               launch_dashboard.py ──► dashboard.html (Zero-CDN HTML5/JS/SVG UI)
                                        ├── Overview & QSS Scorecard (interactive sliders + radar)
                                        ├── 8-Module Evaluation Lab (Modules 1–8 + ALL mode)
                                        └── CSV Export (all 78 stocks × 8 modules × QSS)
```

---

## 2. Core Components

| File | Responsibility |
| :--- | :--- |
| `indian_markets.py` | Defines `INDIAN_SECTORS` (8 sectors, 78 stocks, sector indices, `^NSEI`). Provides `fetch_indian_market_ohlcv()` and `generate_synthetic_indian_ohlcv()` so missing/delisted tickers never drop out of analysis. |
| `quant_engine.py` | Pure mathematical engine implementing Modules 1–8, `compute_qss_8pillar()`, `generate_consolidated_industry_assessment()`, and `run_sector_pipeline()`. Includes pure NumPy fallbacks (`_fit_numpy_garch11`, `_fit_numpy_var`) so missing libraries or singular matrices never crash execution. |
| `update_market_data.py` | Performs one batch `yf.download(..., period="2y")` for all 87 tickers, executes `run_sector_pipeline()` per sector with `preloaded_raw`, and writes `market_data.json` and `sectors_config.json` (including 36-point curves and FEVD adjacency matrices). |
| `terminal.py` | Interactive CLI displaying formatted pandas tables for Modules 1–8, 8-Pillar QSS, and the sector verdict. |
| `dashboard.html` | Self-contained, zero-external-CDN dashboard using vanilla JavaScript and inline SVG. Loads `sectors_config.json` and `market_data.json` via `fetch()` with built-in offline fallback defaults. |
| `App.jsx` | Synchronized React component mirror of the 8-module & 8-pillar QSS workspace. |
| `launch_dashboard.py` / `run_dashboard.bat` | Starts a local Python HTTP server on port `8000` (avoiding `file://` CORS issues) and opens `dashboard.html` in the default browser. |
| `test_quant_engine.py` | Unit and integration tests covering Modules 1–8, 8-pillar QSS, sector taxonomy, pipeline orchestration, and NumPy fallbacks. |
| `docs/` | Overleaf-ready `.tex` sources and compiled `.pdf` books for concept learning and system architecture. |

---

## 3. Resilience & Fallback Design

1. **Delisted / Missing Tickers:** `fetch_indian_market_ohlcv()` detects missing tickers (e.g., `TATAMOTORS.NS`, `LTIM.NS`) and generates factor-aligned synthetic OHLCV aligned to the real market date index.
2. **GARCH Optimizer Fallback:** If `arch` is unavailable or SLSQP fails to converge, `fit_garch_model()` falls back to `_fit_numpy_garch11()`.
3. **VAR / FEVD Fallback:** If `statsmodels` is unavailable or returns are collinear, `compute_fevd_spillover()` falls back to ridge-regularized `_fit_numpy_var()`.
4. **Offline Dashboard Rendering:** `dashboard.html` embeds no external CDN scripts (no `unpkg.com` React/Babel runtime), eliminating blank-screen failures.

---

## 4. Telemetry JSON Schemas

- **`market_data.json`:** Contains `metadata` (`last_updated`, `status`, `total_assets`, `supported_sectors`) and `quotes` keyed by NSE ticker (`price`, `change_pct`, `prev_close`, `day_high`, `day_low`, `volume`).
- **`sectors_config.json`:** Keyed by sector name. Contains macro metrics (`baseAlpha`, `baseBeta`, `corrNifty`, `secCagr`, `secSharpe`, `secMdd`, `avgConsistency`, `avgTurnoverCr`, `avgSysShare`, `ssi`), verdict/rationale, `indexCurve`, `niftyCurve`, `fevdMatrix`, and `stocks[]` containing every metric for Modules 1–8, QSS scores, and downsampled SVG curves (`normCurve`, `drawdownCurve`, `condVolCurve`, `rolling63dCurve`, `vol20dRvol`).
