"""
Unit and Integration Tests for Quant Engine (8-Module & 8-Pillar QSS Edition)
=============================================================================
Tests all 8 Quantitative Evaluation Modules + 8-Pillar QSS + Indian Equity Sector Framework:
1. Return Performance Analysis
2. Risk-Adjusted Performance Analysis
3. Downside Risk Analysis
4. Volatility Analysis (Historical, Parkinson High-Low & GJR-GARCH)
5. Market Sensitivity Analysis (Beta, Alpha, Upside/Downside Capture)
6. Stability & Consistency Analysis (Win Rate, 63D Consistency, Hurst, Gain-to-Pain)
7. Liquidity & Trading Activity Analysis (ADV, Turnover Cr, RVOL, Amihud)
8. Systematic & Idiosyncratic Risk Analysis (CAPM R², Variance Decomp, FEVD Spillover)
"""

import unittest
from unittest.mock import patch
import numpy as np

import indian_markets as im
import quant_engine as qe


class TestQuantEngine8Module(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sector_def = im.get_sector_universe("Banking")
        cls.ohlcv = im.generate_synthetic_indian_ohlcv(cls.sector_def, n_days=300, seed=123)
        cls.prices = cls.ohlcv["close"]
        cls.high = cls.ohlcv["high"]
        cls.low = cls.ohlcv["low"]
        cls.volume = cls.ohlcv["volume"]
        cls.returns = qe.compute_log_returns(cls.prices)
        cls.mkt_idx = cls.sector_def["benchmark_index"]
        cls.sec_idx = cls.sector_def["sector_index"]
        cls.stock_cols = cls.sector_def["stocks"]

    def test_module1_to_8_evaluation(self):
        """Test all 8 quantitative evaluation modules end-to-end on OHLCV data"""
        m1 = qe.compute_module1_return_performance(self.prices, self.returns, benchmark_col=self.mkt_idx, sector_col=self.sec_idx)
        self.assertIn("CAGR", m1["table"].columns)
        self.assertIn("Excess_vs_NIFTY", m1["table"].columns)
        self.assertIn("HDFCBANK.NS", m1["normalized_curves"])

        m2 = qe.compute_module2_risk_adjusted(self.returns, mod1_df=m1["table"], benchmark_col=self.mkt_idx, rf=0.065)
        for col in ["Sharpe_Ratio", "Sortino_Ratio", "Calmar_Ratio", "Treynor_Ratio", "Information_Ratio", "Omega_Ratio"]:
            self.assertIn(col, m2.columns)

        m3 = qe.compute_module3_downside_risk(self.returns, rf=0.065)
        self.assertTrue((m3["table"]["CVaR_95"] >= m3["table"]["Historical_VaR_95"] - 1e-6).all())
        self.assertIn("Ulcer_Index", m3["table"].columns)

        m4 = qe.compute_module4_volatility_analysis(self.returns, high=self.high, low=self.low)
        self.assertIn("Parkinson_Vol", m4["table"].columns)
        self.assertTrue((m4["table"]["Parkinson_Vol"] > 0).all())

        m5 = qe.compute_module5_market_sensitivity(self.returns, benchmark_col=self.mkt_idx, sector_col=self.sec_idx, rf=0.065)
        self.assertIn("Upside_Capture_Pct", m5.columns)
        self.assertIn("Downside_Capture_Pct", m5.columns)

        m6 = qe.compute_module6_stability_consistency(self.returns, rf=0.065)
        self.assertIn("Rolling_63D_Consistency_Pct", m6["table"].columns)
        self.assertIn("Hurst_Exponent", m6["table"].columns)

        m7 = qe.compute_module7_liquidity_activity(self.prices, high=self.high, low=self.low, volume=self.volume)
        self.assertIn("Avg_Turnover_Cr", m7["table"].columns)
        self.assertTrue((m7["table"]["Avg_Turnover_Cr"] > 0).all())
        self.assertIn("Amihud_Illiquidity", m7["table"].columns)

        cond_vols = m4["table"]
        m8 = qe.compute_module8_systematic_idiosyncratic(self.returns, benchmark_col=self.mkt_idx, sector_col=self.sec_idx)
        sys_plus_idio = m8["table"]["Systematic_Risk_Pct"] + m8["table"]["Idiosyncratic_Risk_Pct"]
        for total_pct in sys_plus_idio:
            self.assertAlmostEqual(total_pct, 100.0, places=2)
        self.assertGreaterEqual(m8["spillover"]["ssi"], 0.0)

        # 8-Pillar QSS Scoring
        qss = qe.compute_qss_8pillar(
            self.stock_cols,
            m1["table"], m2, m3["table"], m4["table"], m5, m6["table"], m7["table"], m8["table"]
        )
        self.assertEqual(len(qss), len(self.stock_cols))
        self.assertEqual(sorted(qss["QSS_Rank"].tolist()), list(range(1, len(self.stock_cols) + 1)))
        self.assertTrue(((qss["QSS_Score_100"] >= 5.0) & (qss["QSS_Score_100"] <= 99.0)).all())

    def test_indian_sectors_taxonomy(self):
        """Test Indian Markets Sector Taxonomy & Universe Resolution"""
        sectors = im.list_supported_sectors()
        self.assertEqual(len(sectors), 8)
        for s in ["Banking", "IT", "Pharmaceuticals", "Automobile", "FMCG", "Energy", "Metals", "Financial Services"]:
            self.assertIn(s, sectors)

    def test_sector_pipeline_and_assessment(self):
        """Test Dynamic 8-Module Sector Pipeline & Consolidated Assessment"""
        res = qe.run_sector_pipeline(sector_name="Banking", rf=0.065)
        for key in [
            "module1_return", "module2_risk_adjusted", "module3_downside",
            "module4_volatility", "module5_sensitivity", "module6_stability",
            "module7_liquidity", "module8_systematic", "qss", "consolidated_assessment"
        ]:
            self.assertIn(key, res)
        self.assertNotIn("module5_mvo_backtest", res)

    def test_fallbacks_and_resilience(self):
        """Test econometric model fallbacks for missing statsmodels/arch"""
        r_series = self.returns["HDFCBANK.NS"]
        numpy_garch = qe._fit_numpy_garch11(r_series, "GJR-GARCH")
        self.assertIn("conditional_volatility", numpy_garch)
        self.assertGreater(numpy_garch["persistence"], 0.8)

        with patch("quant_engine.VAR", None):
            spill_fallback = qe.compute_fevd_spillover(self.returns, max_lags=1, forecast_horizon=10)
            self.assertIn("fevd_matrix", spill_fallback)
            self.assertGreaterEqual(spill_fallback["ssi"], 0.0)


if __name__ == "__main__":
    unittest.main()
