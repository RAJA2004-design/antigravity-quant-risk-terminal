"""
Indian Equity Market Sector Taxonomy & Universe Resolver
=========================================================
Dynamically maps any Indian industry / sector to its:
1. Sectoral Index (e.g. NIFTY BANK, NIFTY IT, NIFTY PHARMA, NIFTY AUTO, NIFTY FMCG, etc.)
2. Listed constituent equities on the National Stock Exchange of India (NSE: *.NS)
3. Overall Market Benchmark: NIFTY 50 (^NSEI)
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

try:
    import yfinance as yf
except ImportError:
    yf = None

MARKET_BENCHMARK = "^NSEI"  # NIFTY 50 Index

INDIAN_SECTORS: Dict[str, Dict[str, Any]] = {
    "Banking": {
        "name": "Banking & Financial Intermediation",
        "aliases": ["banking", "bank", "banks", "nifty bank", "banknifty"],
        "sector_index": "^NSEBANK",
        "index_name": "NIFTY BANK",
        "benchmark_index": MARKET_BENCHMARK,
        "stocks": [
            "HDFCBANK.NS",
            "ICICIBANK.NS",
            "SBIN.NS",
            "KOTAKBANK.NS",
            "AXISBANK.NS",
            "INDUSINDBK.NS",
            "BANKBARODA.NS",
            "PNB.NS",
            "FEDERALBNK.NS",
            "IDFCFIRSTB.NS",
            "AUBANK.NS",
            "BANDHANBNK.NS"
        ],
        "stock_names": {
            "HDFCBANK.NS": "HDFC Bank Ltd.",
            "ICICIBANK.NS": "ICICI Bank Ltd.",
            "SBIN.NS": "State Bank of India",
            "KOTAKBANK.NS": "Kotak Mahindra Bank Ltd.",
            "AXISBANK.NS": "Axis Bank Ltd.",
            "INDUSINDBK.NS": "IndusInd Bank Ltd.",
            "BANKBARODA.NS": "Bank of Baroda",
            "PNB.NS": "Punjab National Bank",
            "FEDERALBNK.NS": "Federal Bank Ltd.",
            "IDFCFIRSTB.NS": "IDFC FIRST Bank Ltd.",
            "AUBANK.NS": "AU Small Finance Bank Ltd.",
            "BANDHANBNK.NS": "Bandhan Bank Ltd.",
            "^NSEBANK": "NIFTY BANK Index",
            "^NSEI": "NIFTY 50 Benchmark"
        },
        "description": "Commercial, retail, and public sector banking institutions in India."
    },
    "IT": {
        "name": "Information Technology & Software Services",
        "aliases": ["it", "tech", "technology", "software", "nifty it"],
        "sector_index": "^CNXIT",
        "index_name": "NIFTY IT",
        "benchmark_index": MARKET_BENCHMARK,
        "stocks": [
            "TCS.NS",
            "INFY.NS",
            "HCLTECH.NS",
            "WIPRO.NS",
            "LTIM.NS",
            "TECHM.NS",
            "PERSISTENT.NS",
            "COFORGE.NS",
            "MPHASIS.NS",
            "LTTS.NS"
        ],
        "stock_names": {
            "TCS.NS": "Tata Consultancy Services Ltd.",
            "INFY.NS": "Infosys Ltd.",
            "HCLTECH.NS": "HCL Technologies Ltd.",
            "WIPRO.NS": "Wipro Ltd.",
            "LTIM.NS": "LTIMindtree Ltd.",
            "TECHM.NS": "Tech Mahindra Ltd.",
            "PERSISTENT.NS": "Persistent Systems Ltd.",
            "COFORGE.NS": "Coforge Ltd.",
            "MPHASIS.NS": "Mphasis Ltd.",
            "LTTS.NS": "L&T Technology Services Ltd.",
            "^CNXIT": "NIFTY IT Index",
            "^NSEI": "NIFTY 50 Benchmark"
        },
        "description": "Global enterprise software, digital consulting, and IT services providers."
    },
    "Pharmaceuticals": {
        "name": "Pharmaceuticals & Healthcare",
        "aliases": ["pharmaceuticals", "pharma", "healthcare", "biotech", "nifty pharma"],
        "sector_index": "^CNXPHARMA",
        "index_name": "NIFTY PHARMA",
        "benchmark_index": MARKET_BENCHMARK,
        "stocks": [
            "SUNPHARMA.NS",
            "DRREDDY.NS",
            "CIPLA.NS",
            "DIVISLAB.NS",
            "LUPIN.NS",
            "TORNTPHARM.NS",
            "ZYDUSLIFE.NS",
            "MANKIND.NS",
            "AUROPHARMA.NS",
            "ALKEM.NS"
        ],
        "stock_names": {
            "SUNPHARMA.NS": "Sun Pharmaceutical Industries Ltd.",
            "DRREDDY.NS": "Dr. Reddy's Laboratories Ltd.",
            "CIPLA.NS": "Cipla Ltd.",
            "DIVISLAB.NS": "Divi's Laboratories Ltd.",
            "LUPIN.NS": "Lupin Ltd.",
            "TORNTPHARM.NS": "Torrent Pharmaceuticals Ltd.",
            "ZYDUSLIFE.NS": "Zydus Lifesciences Ltd.",
            "MANKIND.NS": "Mankind Pharma Ltd.",
            "AUROPHARMA.NS": "Aurobindo Pharma Ltd.",
            "ALKEM.NS": "Alkem Laboratories Ltd.",
            "^CNXPHARMA": "NIFTY PHARMA Index",
            "^NSEI": "NIFTY 50 Benchmark"
        },
        "description": "Active pharmaceutical ingredients (API), generic formulations, and clinical therapeutics."
    },
    "Automobile": {
        "name": "Automobile & Auto Components",
        "aliases": ["automobile", "auto", "automotive", "vehicles", "nifty auto"],
        "sector_index": "^CNXAUTO",
        "index_name": "NIFTY AUTO",
        "benchmark_index": MARKET_BENCHMARK,
        "stocks": [
            "TATAMOTORS.NS",
            "M&M.NS",
            "MARUTI.NS",
            "BAJAJ-AUTO.NS",
            "EICHERMOT.NS",
            "TVSMOTOR.NS",
            "HEROMOTOCO.NS",
            "BHARATFORG.NS",
            "ASHOKLEY.NS",
            "APOLLOTYRE.NS"
        ],
        "stock_names": {
            "TATAMOTORS.NS": "Tata Motors Ltd.",
            "M&M.NS": "Mahindra & Mahindra Ltd.",
            "MARUTI.NS": "Maruti Suzuki India Ltd.",
            "BAJAJ-AUTO.NS": "Bajaj Auto Ltd.",
            "EICHERMOT.NS": "Eicher Motors Ltd.",
            "TVSMOTOR.NS": "TVS Motor Company Ltd.",
            "HEROMOTOCO.NS": "Hero MotoCorp Ltd.",
            "BHARATFORG.NS": "Bharat Forge Ltd.",
            "ASHOKLEY.NS": "Ashok Leyland Ltd.",
            "APOLLOTYRE.NS": "Apollo Tyres Ltd.",
            "^CNXAUTO": "NIFTY AUTO Index",
            "^NSEI": "NIFTY 50 Benchmark"
        },
        "description": "Passenger vehicles, 2-wheelers, commercial transport, and EV mobility manufacturers."
    },
    "FMCG": {
        "name": "Fast-Moving Consumer Goods",
        "aliases": ["fmcg", "consumer", "consumer goods", "staples", "nifty fmcg"],
        "sector_index": "^CNXFMCG",
        "index_name": "NIFTY FMCG",
        "benchmark_index": MARKET_BENCHMARK,
        "stocks": [
            "ITC.NS",
            "HINDUNILVR.NS",
            "NESTLEIND.NS",
            "BRITANNIA.NS",
            "TATACONSUM.NS",
            "GODREJCP.NS",
            "DABUR.NS",
            "MARICO.NS",
            "COLPAL.NS",
            "VBL.NS"
        ],
        "stock_names": {
            "ITC.NS": "ITC Ltd.",
            "HINDUNILVR.NS": "Hindustan Unilever Ltd.",
            "NESTLEIND.NS": "Nestle India Ltd.",
            "BRITANNIA.NS": "Britannia Industries Ltd.",
            "TATACONSUM.NS": "Tata Consumer Products Ltd.",
            "GODREJCP.NS": "Godrej Consumer Products Ltd.",
            "DABUR.NS": "Dabur India Ltd.",
            "MARICO.NS": "Marico Ltd.",
            "COLPAL.NS": "Colgate-Palmolive (India) Ltd.",
            "VBL.NS": "Varun Beverages Ltd.",
            "^CNXFMCG": "NIFTY FMCG Index",
            "^NSEI": "NIFTY 50 Benchmark"
        },
        "description": "Essential household products, packaged foods, beverages, and personal care staples."
    },
    "Energy": {
        "name": "Energy, Oil, Gas & Utilities",
        "aliases": ["energy", "oil", "gas", "power", "utilities", "nifty energy"],
        "sector_index": "^CNXENERGY",
        "index_name": "NIFTY ENERGY",
        "benchmark_index": MARKET_BENCHMARK,
        "stocks": [
            "RELIANCE.NS",
            "ONGC.NS",
            "NTPC.NS",
            "POWERGRID.NS",
            "COALINDIA.NS",
            "BPCL.NS",
            "IOC.NS",
            "GAIL.NS",
            "TATAPOWER.NS",
            "ADANIGREEN.NS"
        ],
        "stock_names": {
            "RELIANCE.NS": "Reliance Industries Ltd.",
            "ONGC.NS": "Oil and Natural Gas Corporation Ltd.",
            "NTPC.NS": "NTPC Ltd.",
            "POWERGRID.NS": "Power Grid Corporation of India Ltd.",
            "COALINDIA.NS": "Coal India Ltd.",
            "BPCL.NS": "Bharat Petroleum Corporation Ltd.",
            "IOC.NS": "Indian Oil Corporation Ltd.",
            "GAIL.NS": "GAIL (India) Ltd.",
            "TATAPOWER.NS": "Tata Power Company Ltd.",
            "ADANIGREEN.NS": "Adani Green Energy Ltd.",
            "^CNXENERGY": "NIFTY ENERGY Index",
            "^NSEI": "NIFTY 50 Benchmark"
        },
        "description": "Upstream hydrocarbon exploration, downstream refining, transmission, and clean power generation."
    },
    "Metals": {
        "name": "Metals & Industrial Mining",
        "aliases": ["metals", "metal", "mining", "steel", "nifty metal"],
        "sector_index": "^CNXMETAL",
        "index_name": "NIFTY METAL",
        "benchmark_index": MARKET_BENCHMARK,
        "stocks": [
            "TATASTEEL.NS",
            "JSWSTEEL.NS",
            "HINDALCO.NS",
            "VEDL.NS",
            "JINDALSTEL.NS",
            "NMDC.NS",
            "SAIL.NS",
            "NATIONALUM.NS"
        ],
        "stock_names": {
            "TATASTEEL.NS": "Tata Steel Ltd.",
            "JSWSTEEL.NS": "JSW Steel Ltd.",
            "HINDALCO.NS": "Hindalco Industries Ltd.",
            "VEDL.NS": "Vedanta Ltd.",
            "JINDALSTEL.NS": "Jindal Steel & Power Ltd.",
            "NMDC.NS": "NMDC Ltd.",
            "SAIL.NS": "Steel Authority of India Ltd.",
            "NATIONALUM.NS": "National Aluminium Company Ltd.",
            "^CNXMETAL": "NIFTY METAL Index",
            "^NSEI": "NIFTY 50 Benchmark"
        },
        "description": "Ferrous and non-ferrous metallics, steel manufacturing, and mineral extraction."
    },
    "Financial Services": {
        "name": "Financial Services (Diversified & NBFCs)",
        "aliases": ["financial services", "financials", "finance", "nbfc", "nifty fin service"],
        "sector_index": "NIFTY_FIN_SERVICE.NS",
        "index_name": "NIFTY FIN SERVICE",
        "benchmark_index": MARKET_BENCHMARK,
        "stocks": [
            "BAJFINANCE.NS",
            "BAJAJFINSV.NS",
            "HDFCLIFE.NS",
            "SBILIFE.NS",
            "ICICIPRULI.NS",
            "MUTHOOTFIN.NS",
            "SHRIRAMFIN.NS",
            "CHOLAFIN.NS"
        ],
        "stock_names": {
            "BAJFINANCE.NS": "Bajaj Finance Ltd.",
            "BAJAJFINSV.NS": "Bajaj Finserv Ltd.",
            "HDFCLIFE.NS": "HDFC Life Insurance Company Ltd.",
            "SBILIFE.NS": "SBI Life Insurance Company Ltd.",
            "ICICIPRULI.NS": "ICICI Prudential Life Insurance Ltd.",
            "MUTHOOTFIN.NS": "Muthoot Finance Ltd.",
            "SHRIRAMFIN.NS": "Shriram Finance Ltd.",
            "CHOLAFIN.NS": "Cholamandalam Investment and Finance Ltd.",
            "NIFTY_FIN_SERVICE.NS": "NIFTY FINANCIAL SERVICES Index",
            "^NSEI": "NIFTY 50 Benchmark"
        },
        "description": "Consumer credit, life insurance, gold loans, vehicle financing, and wealth management."
    }
}


def list_supported_sectors() -> List[str]:
    """Return canonical names of all supported Indian sectors."""
    return list(INDIAN_SECTORS.keys())


def resolve_sector(query: str) -> str:
    """
    Case-insensitive fuzzy match for industry / sector names.
    Supports queries like 'bank', 'it', 'pharma', 'fmcg', 'auto', 'energy', 'metal'.
    """
    clean_q = query.lower().strip()
    for canonical_name, defn in INDIAN_SECTORS.items():
        if clean_q == canonical_name.lower():
            return canonical_name
        for alias in defn["aliases"]:
            if alias in clean_q or clean_q in alias:
                return canonical_name

    # Default fallback
    return "Banking"


def get_sector_universe(sector_name: str) -> Dict[str, Any]:
    """
    Retrieve full sector definition including stocks, sector index, and market benchmark.
    """
    canonical = resolve_sector(sector_name)
    defn = INDIAN_SECTORS[canonical].copy()
    defn["canonical_name"] = canonical
    # Complete ticker universe including sectoral index and market benchmark
    defn["all_tickers"] = defn["stocks"] + [defn["sector_index"], defn["benchmark_index"]]
    return defn


def generate_synthetic_indian_ohlcv(
    sector_def: Dict[str, Any],
    n_days: int = 504,
    date_index: Optional[pd.DatetimeIndex] = None,
    seed: int = 101
) -> Dict[str, pd.DataFrame]:
    """
    Generate realistic multi-asset OHLCV time series tailored for the Indian Equity Market (INR).
    Incorporates NIFTY market factor, sectoral co-movement, intraday High/Low range, and Volume dynamics.
    """
    rng = np.random.default_rng(seed)
    tickers = sector_def["all_tickers"]
    n_assets = len(tickers)

    price_anchors = {
        "^NSEI": 24500.0, "^NSEBANK": 51200.0, "^CNXIT": 41800.0, "^CNXPHARMA": 22400.0,
        "^CNXAUTO": 25600.0, "^CNXFMCG": 58200.0, "^CNXENERGY": 39500.0, "^CNXMETAL": 9800.0,
        "NIFTY_FIN_SERVICE.NS": 23800.0,
        "HDFCBANK.NS": 1720.0, "ICICIBANK.NS": 1260.0, "SBIN.NS": 810.0, "KOTAKBANK.NS": 1780.0,
        "AXISBANK.NS": 1180.0, "INDUSINDBK.NS": 1480.0, "BANKBARODA.NS": 254.0, "PNB.NS": 112.0,
        "FEDERALBNK.NS": 198.0, "IDFCFIRSTB.NS": 72.5, "AUBANK.NS": 615.0, "BANDHANBNK.NS": 178.0,
        "TCS.NS": 4150.0, "INFY.NS": 1820.0, "HCLTECH.NS": 1840.0, "WIPRO.NS": 540.0,
        "LTIM.NS": 5940.0, "TECHM.NS": 1680.0, "PERSISTENT.NS": 5450.0, "COFORGE.NS": 7850.0,
        "MPHASIS.NS": 2980.0, "LTTS.NS": 5320.0,
        "SUNPHARMA.NS": 1860.0, "DRREDDY.NS": 6850.0, "CIPLA.NS": 1540.0, "DIVISLAB.NS": 5890.0,
        "LUPIN.NS": 2180.0, "TORNTPHARM.NS": 3450.0, "ZYDUSLIFE.NS": 1120.0, "MANKIND.NS": 2560.0,
        "AUROPHARMA.NS": 1380.0, "ALKEM.NS": 5480.0,
        "TATAMOTORS.NS": 980.0, "M&M.NS": 2940.0, "MARUTI.NS": 12400.0, "BAJAJ-AUTO.NS": 9850.0,
        "EICHERMOT.NS": 4950.0, "TVSMOTOR.NS": 2540.0, "HEROMOTOCO.NS": 4850.0, "BHARATFORG.NS": 1480.0,
        "ASHOKLEY.NS": 224.0, "APOLLOTYRE.NS": 498.0,
        "ITC.NS": 485.0, "HINDUNILVR.NS": 2520.0, "NESTLEIND.NS": 2380.0, "BRITANNIA.NS": 5450.0,
        "TATACONSUM.NS": 1080.0, "GODREJCP.NS": 1280.0, "DABUR.NS": 545.0, "MARICO.NS": 645.0,
        "COLPAL.NS": 3480.0, "VBL.NS": 625.0,
        "RELIANCE.NS": 2880.0, "ONGC.NS": 275.0, "NTPC.NS": 395.0, "POWERGRID.NS": 325.0,
        "COALINDIA.NS": 465.0, "BPCL.NS": 345.0, "IOC.NS": 155.0, "GAIL.NS": 215.0,
        "TATAPOWER.NS": 435.0, "ADANIGREEN.NS": 1780.0,
        "TATASTEEL.NS": 155.0, "JSWSTEEL.NS": 985.0, "HINDALCO.NS": 685.0, "VEDL.NS": 475.0,
        "JINDALSTEL.NS": 995.0, "NMDC.NS": 235.0, "SAIL.NS": 135.0, "NATIONALUM.NS": 215.0,
        "BAJFINANCE.NS": 6950.0, "BAJAJFINSV.NS": 1780.0, "HDFCLIFE.NS": 725.0, "SBILIFE.NS": 1640.0,
        "ICICIPRULI.NS": 735.0, "MUTHOOTFIN.NS": 1940.0, "SHRIRAMFIN.NS": 3120.0, "CHOLAFIN.NS": 1420.0,
    }

    if date_index is None:
        date_index = pd.date_range(end=pd.Timestamp.today().normalize(), periods=n_days, freq="B")
    else:
        n_days = len(date_index)

    market_drift = 0.13 / 252.0
    market_vol = 0.14 / np.sqrt(252.0)
    market_ret = rng.normal(market_drift, market_vol, n_days)

    sector_beta = 1.08
    sector_idio = rng.normal(0.02 / 252.0, 0.08 / np.sqrt(252.0), n_days)
    sector_ret = sector_beta * market_ret + sector_idio

    closes = np.zeros((n_days, n_assets))
    highs = np.zeros((n_days, n_assets))
    lows = np.zeros((n_days, n_assets))
    volumes = np.zeros((n_days, n_assets))

    for idx, t in enumerate(tickers):
        ticker_seed = sum(ord(ch) for ch in t)
        t_rng = np.random.default_rng(seed + ticker_seed)

        if t == sector_def["benchmark_index"]:
            ret = market_ret
            daily_vol = market_vol
            adv_base = 25_000_000.0
        elif t == sector_def["sector_index"]:
            ret = sector_ret
            daily_vol = 0.18 / np.sqrt(252.0)
            adv_base = 12_000_000.0
        else:
            beta_mkt = 0.65 + 0.65 * t_rng.random()
            beta_sec = 0.35 + 0.50 * t_rng.random()
            alpha_daily = (-0.02 + 0.10 * t_rng.random()) / 252.0
            idio_vol = (0.15 + 0.15 * t_rng.random()) / np.sqrt(252.0)
            ret = alpha_daily + beta_mkt * market_ret + beta_sec * sector_ret + t_rng.normal(0.0, idio_vol, n_days)
            daily_vol = np.std(ret) + 1e-4
            base_p = price_anchors.get(t, 1000.0)
            # Turnover anchor ~ 200-1500 Cr INR daily
            target_turnover_inr = (200.0 + 1300.0 * t_rng.random()) * 1e7
            adv_base = max(150_000.0, target_turnover_inr / base_p)

        base_p = price_anchors.get(t, 1000.0)
        close_path = base_p * np.exp(np.cumsum(ret))
        # Adjust final close near anchor for realistic prices
        scale_factor = base_p / close_path[-1]
        close_path = close_path * scale_factor

        spread_half = np.abs(t_rng.normal(0.011, 0.004, n_days)) + 0.4 * np.abs(ret)
        high_path = close_path * (1.0 + spread_half)
        low_path = close_path * np.maximum(0.90, 1.0 - spread_half * 0.95)
        vol_noise = np.exp(t_rng.normal(0.0, 0.38, n_days))
        vol_spike = 1.0 + 2.5 * np.minimum(0.08, np.abs(ret)) / (daily_vol + 1e-4)
        vol_path = np.maximum(10_000.0, adv_base * vol_noise * (0.7 + 0.25 * vol_spike))

        closes[:, idx] = close_path
        highs[:, idx] = high_path
        lows[:, idx] = low_path
        volumes[:, idx] = np.round(vol_path)

    return {
        "close": pd.DataFrame(closes, index=date_index, columns=tickers),
        "high": pd.DataFrame(highs, index=date_index, columns=tickers),
        "low": pd.DataFrame(lows, index=date_index, columns=tickers),
        "volume": pd.DataFrame(volumes, index=date_index, columns=tickers),
    }


def generate_synthetic_indian_market_data(
    sector_def: Dict[str, Any],
    n_days: int = 756,
    seed: int = 101
) -> pd.DataFrame:
    """
    Generate realistic multi-asset Close price time series tailored for the Indian Equity Market (INR).
    """
    return generate_synthetic_indian_ohlcv(sector_def, n_days=n_days, seed=seed)["close"]


def _extract_ohlcv_field(raw_data: pd.DataFrame, field: str, ticker: str) -> Optional[pd.Series]:
    """Safely extract OHLCV column for a ticker from yfinance MultiIndex or single DataFrame."""
    try:
        if isinstance(raw_data.columns, pd.MultiIndex):
            if field in raw_data.columns.get_level_values(0):
                sub = raw_data[field]
                if ticker in sub.columns:
                    return sub[ticker]
            if ticker in raw_data.columns.get_level_values(0):
                sub = raw_data[ticker]
                if field in sub.columns:
                    return sub[field]
        elif field in raw_data.columns:
            return raw_data[field]
    except Exception:
        pass
    return None


def fetch_indian_market_ohlcv(
    sector_name: str,
    start_date: str = "2023-01-01",
    end_date: Optional[str] = None,
    preloaded_raw: Optional[pd.DataFrame] = None
) -> Tuple[Dict[str, pd.DataFrame], Dict[str, Any]]:
    """
    Fetch historical OHLCV (Close, High, Low, Volume) for the selected Indian industry universe.
    Ensures every constituent stock and index in the sector has a complete series by seamlessly
    synthesizing factor-aligned series for any missing/delisted tickers.
    Returns (ohlcv_dict, sector_def).
    """
    sector_def = get_sector_universe(sector_name)
    tickers = sector_def["all_tickers"]

    raw_data = preloaded_raw
    if raw_data is None and yf is not None:
        try:
            raw_data = yf.download(
                tickers,
                start=start_date,
                end=end_date,
                progress=False,
                auto_adjust=True,
                threads=True,
            )
        except Exception:
            raw_data = None

    if isinstance(raw_data, pd.DataFrame) and not raw_data.empty:
        # Determine common valid trading dates from tickers that succeeded
        close_cols = {}
        high_cols = {}
        low_cols = {}
        vol_cols = {}

        for t in tickers:
            s_close = _extract_ohlcv_field(raw_data, "Close", t)
            if s_close is not None and s_close.dropna().count() > 60:
                s_c = s_close.ffill().bfill()
                s_h = _extract_ohlcv_field(raw_data, "High", t)
                s_l = _extract_ohlcv_field(raw_data, "Low", t)
                s_v = _extract_ohlcv_field(raw_data, "Volume", t)

                close_cols[t] = s_c
                high_cols[t] = s_h.ffill().bfill() if s_h is not None and s_h.dropna().count() > 20 else s_c * 1.012
                low_cols[t] = s_l.ffill().bfill() if s_l is not None and s_l.dropna().count() > 20 else s_c * 0.988
                if s_v is not None and s_v.dropna().count() > 20 and s_v.dropna().mean() > 0:
                    vol_cols[t] = s_v.ffill().bfill().clip(lower=1.0)
                else:
                    # Indices (like ^NSEI, ^NSEBANK) sometimes report 0 volume on Yahoo Finance
                    vol_cols[t] = pd.Series(10_000_000.0, index=s_c.index)

        if len(close_cols) >= 3:
            df_close = pd.DataFrame(close_cols).dropna(how="all").ffill().bfill()
            df_high = pd.DataFrame(high_cols).reindex(df_close.index).ffill().bfill()
            df_low = pd.DataFrame(low_cols).reindex(df_close.index).ffill().bfill()
            df_vol = pd.DataFrame(vol_cols).reindex(df_close.index).ffill().bfill()

            # Fill any missing or delisted tickers using factor-aligned synthetic OHLCV over the exact same date_index
            missing = [t for t in tickers if t not in df_close.columns]
            if missing:
                synth = generate_synthetic_indian_ohlcv(sector_def, date_index=df_close.index, seed=202)
                for t in missing:
                    df_close[t] = synth["close"][t]
                    df_high[t] = synth["high"][t]
                    df_low[t] = synth["low"][t]
                    df_vol[t] = synth["volume"][t]

            # Reorder columns consistently
            df_close = df_close[tickers]
            df_high = df_high[tickers]
            df_low = df_low[tickers]
            df_vol = df_vol[tickers]

            sub_def = sector_def.copy()
            sub_def["active_tickers"] = tickers
            sub_def["active_stocks"] = [c for c in tickers if c not in [sector_def["sector_index"], sector_def["benchmark_index"]]]
            sub_def["synthesized_tickers"] = missing
            return {"close": df_close, "high": df_high, "low": df_low, "volume": df_vol}, sub_def

    # Seamless full synthetic OHLCV fallback
    ohlcv_synth = generate_synthetic_indian_ohlcv(sector_def)
    sub_def = sector_def.copy()
    sub_def["active_tickers"] = list(ohlcv_synth["close"].columns)
    sub_def["active_stocks"] = [c for c in ohlcv_synth["close"].columns if c not in [sector_def["sector_index"], sector_def["benchmark_index"]]]
    sub_def["synthesized_tickers"] = list(ohlcv_synth["close"].columns)
    return ohlcv_synth, sub_def


def fetch_indian_market_data(
    sector_name: str,
    start_date: str = "2023-01-01",
    end_date: Optional[str] = None
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Fetch historical Close prices for the selected Indian industry universe:
    Returns (price_df, sector_def)
    """
    ohlcv, sub_def = fetch_indian_market_ohlcv(sector_name, start_date=start_date, end_date=end_date)
    return ohlcv["close"], sub_def
