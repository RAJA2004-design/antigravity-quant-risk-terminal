"""
Quant Risk Terminal - Interactive CLI Application (Indian Equity Market Edition)
================================================================================
8-Module Empirical Evaluation & 8-Pillar QSS Engine supporting all NSE sectors:
1. Return Performance Analysis
2. Risk-Adjusted Performance Analysis
3. Downside Risk Analysis
4. Volatility Analysis
5. Market Sensitivity Analysis
6. Stability & Consistency Analysis
7. Liquidity & Trading Activity Analysis
8. Systematic & Idiosyncratic Risk Analysis (including Diebold-Yilmaz FEVD)
+ 8-Pillar Quantitative Security Scoring (QSS)
"""

import argparse
import pandas as pd
import indian_markets as im
from quant_engine import run_sector_pipeline


def print_banner():
    banner = r"""
========================================================================================
   __ _ _  _ _____ ___ ___ ___   _____   _____ ___ ___ _  _ _ ___  _   _   ___ ___ ___ 
  /  \ | \| |_   _|_ _/ __| _ \ /   \ \ / /_ _|_ _|_ _| \| | _ \/_\ | | |   \ __/ __|
 | /\ || .` | | |  | | (_ |   / | - |\ V / | | | | | || .` |  _/ _ \| |_| |) | _|\__ \
 |_||_||_|\_| |_| |___\___|_|_\ |_|_| \_/ |___|___|___|_|\_|_|/_/ \_\___|___/___|___/
        INDIAN EQUITY MARKET 8-MODULE QUANTITATIVE EVALUATION & QSS TERMINAL
========================================================================================
"""
    print(banner)


def run_cli():
    print_banner()
    parser = argparse.ArgumentParser(description="Antigravity Indian Equity 8-Module Quantitative Risk Terminal")
    parser.add_argument("--sector", type=str, default="Banking",
                        help="Indian sector (Banking, IT, Pharma, Auto, FMCG, Energy, Metals, FinServices)")
    parser.add_argument("--list-sectors", action="store_true",
                        help="List all supported Indian equity market sectors")
    parser.add_argument("--rf", type=float, default=0.065,
                        help="Annualized Indian risk-free rate (e.g. 0.065 for 6.5%% G-Sec yield)")
    parser.add_argument("--module", type=str,
                        choices=["1", "2", "3", "4", "5", "6", "7", "8", "qss", "all"],
                        default="all",
                        help="Module to execute (1-8, qss, or all)")
    args = parser.parse_args()

    if args.list_sectors:
        print("\nSupported Indian Equity Sectors on NSE:")
        for sec in im.list_supported_sectors():
            defn = im.get_sector_universe(sec)
            print(f"  - {sec:20s} -> Sector Index: {defn['sector_index']:20s} ({len(defn['stocks'])} stocks)")
        print(f"  - Benchmark Index      -> {im.MARKET_BENCHMARK} (NIFTY 50)")
        return

    canonical_sector = im.resolve_sector(args.sector)
    sector_def = im.get_sector_universe(canonical_sector)
    print(f"[*] Target Industry        : {canonical_sector} ({sector_def['name']})")
    print(f"[*] Sector Index           : {sector_def['sector_index']} ({sector_def['index_name']})")
    print(f"[*] Market Benchmark       : {sector_def['benchmark_index']} (NIFTY 50)")
    print(f"[*] Constituents           : {len(sector_def['stocks'])} listed NSE equities")
    print(f"[*] Risk-Free Rate (rf)    : {args.rf*100:.2f}% (RBI G-Sec proxy)\n")

    print("[*] Ingesting multi-year OHLCV market data & running 8-module evaluation...")
    results = run_sector_pipeline(sector_name=canonical_sector, rf=args.rf)

    mod1 = results["module1_return"]["table"]
    mod2 = results["module2_risk_adjusted"]
    mod3 = results["module3_downside"]["table"]
    mod4 = results["module4_volatility"]["table"]
    vol_comp = results["module4_vol_comparison"]
    mod5 = results["module5_sensitivity"]
    mod6 = results["module6_stability"]["table"]
    mod7 = results["module7_liquidity"]["table"]
    mod8 = results["module8_systematic"]["table"]
    spillover = results["module8_systematic"]["spillover"]
    qss = results["qss"]
    assessment = results["consolidated_assessment"]

    if args.module in ["1", "all"]:
        print("\n" + "=" * 96)
        print(f" MODULE 1: RETURN PERFORMANCE ANALYSIS ({canonical_sector} + INDICES)")
        print("=" * 96)
        print(mod1[["Last_Price", "Ret_1D", "Ret_1M", "Ret_3M", "Ret_6M", "Ret_1Y", "CAGR", "Excess_vs_NIFTY"]].round(4).to_string())

    if args.module in ["2", "all"]:
        print("\n" + "=" * 96)
        print(f" MODULE 2: RISK-ADJUSTED PERFORMANCE ANALYSIS")
        print("=" * 96)
        print(mod2.round(4).to_string())

    if args.module in ["3", "all"]:
        print("\n" + "=" * 96)
        print(f" MODULE 3: DOWNSIDE RISK ANALYSIS")
        print("=" * 96)
        print(mod3.round(4).to_string())

    if args.module in ["4", "all"]:
        print("\n" + "=" * 96)
        print(f" MODULE 4: VOLATILITY ANALYSIS (HISTORICAL, PARKINSON & GJR-GARCH)")
        print("=" * 96)
        print(mod4[["Ann_Hist_Vol", "Parkinson_Vol", "GARCH_Alpha", "GARCH_Beta", "GARCH_Gamma", "Persistence", "Half_Life_Days", "Vol_Forecast_1D"]].round(4).to_string())
        print(f"\n[*] Index Volatility Model Comparison ({sector_def['sector_index']}):")
        print(vol_comp.round(4).to_string())

    if args.module in ["5", "all"]:
        print("\n" + "=" * 96)
        print(f" MODULE 5: MARKET SENSITIVITY ANALYSIS (vs {sector_def['benchmark_index']})")
        print("=" * 96)
        print(mod5[["Beta_NIFTY", "Beta_Sector", "Corr_NIFTY", "Jensen_Alpha", "Upside_Capture_Pct", "Downside_Capture_Pct", "Capture_Spread_Pct", "Bull_Beta", "Bear_Beta"]].round(4).to_string())

    if args.module in ["6", "all"]:
        print("\n" + "=" * 96)
        print(f" MODULE 6: STABILITY & CONSISTENCY ANALYSIS")
        print("=" * 96)
        print(mod6.round(4).to_string())

    if args.module in ["7", "all"]:
        print("\n" + "=" * 96)
        print(f" MODULE 7: LIQUIDITY & TRADING ACTIVITY ANALYSIS")
        print("=" * 96)
        print(mod7[["ADV_20D", "Avg_Turnover_Cr", "Relative_Volume_RVOL", "Amihud_Illiquidity", "Volume_CV", "High_Low_Spread_Pct"]].round(4).to_string())

    if args.module in ["8", "all"]:
        print("\n" + "=" * 96)
        print(f" MODULE 8: SYSTEMATIC & IDIOSYNCRATIC RISK ANALYSIS (CAPM R² + DIEBOLD-YILMAZ FEVD)")
        print("=" * 96)
        print(mod8[["Total_Vol", "Market_R2", "Systematic_Risk_Pct", "Idiosyncratic_Risk_Pct", "FEVD_To_Others", "FEVD_From_Others", "FEVD_Net_Spillover"]].round(4).to_string())
        print(f"\n[>>>] {canonical_sector.upper()} SYSTEMIC SPILLOVER INDEX (SSI): {spillover['ssi']:.2f}%")

    if args.module in ["qss", "all"]:
        print("\n" + "=" * 96)
        print(f" 8-PILLAR QUANTITATIVE SECURITY SCORING (QSS) LEADERBOARD")
        print("=" * 96)
        print(qss[["QSS_Rank", "QSS_Score_100", "QSS_Composite", "Conviction_Rating", "Z_Return", "Z_RiskAdj", "Z_Downside", "Z_Sensitivity", "Z_Liquidity"]].round(3).to_string())

    print("\n" + "=" * 96)
    print(f" CONSOLIDATED INDUSTRY ASSESSMENT: {canonical_sector.upper()} SECTOR")
    print("=" * 96)
    print(f"[*] STRATEGIC VERDICT : {assessment['verdict']}")
    print(f"[*] RATIONALE         : {assessment['rationale']}\n")
    print("[*] Key Sector Diagnostics:")
    print(f"    - Beta to NIFTY 50        : {assessment['macro_metrics']['beta_to_nifty']:.4f} (Corr: {assessment['macro_metrics']['correlation_to_nifty']:.4f})")
    print(f"    - Sector Jensen's Alpha   : {assessment['macro_metrics']['jensen_alpha']*100:+.2f}%")
    print(f"    - Avg 63D Consistency     : {assessment['stability_and_liquidity']['average_63d_consistency_pct']:.1f}%")
    print(f"    - Avg Daily Turnover      : INR {assessment['stability_and_liquidity']['average_daily_turnover_cr']:.1f} Cr")
    print(f"    - Sector Spillover (SSI)  : {assessment['network_connectedness']['systemic_spillover_index']:.2f}%")
    print(f"    - Top Tier 1 QSS Picks    : {', '.join(assessment['conviction_stock_picks']['tier1_top_conviction'])}")
    print(f"    - High Tail Risk Caution  : {', '.join(assessment['conviction_stock_picks']['laggards_high_tail_risk'])}")
    print("=" * 96 + "\n")


if __name__ == "__main__":
    run_cli()
