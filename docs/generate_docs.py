"""
PDF Documentation Generator — Antigravity Quant Risk Terminal (8-Module Edition)
================================================================================
Generates two publication-grade PDFs directly from live `sectors_config.json` data
using `matplotlib` (for rendered LaTeX equations & architecture/data diagrams) and `fpdf`:
1. docs/Concept_Learning_Guide.pdf
2. docs/Project_Architecture_Workflow.pdf

Companion Overleaf-ready LaTeX source files live alongside them:
- docs/Concept_Learning_Guide.tex
- docs/Project_Architecture_Workflow.tex
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from fpdf import FPDF

DOCS_DIR = Path(__file__).resolve().parent
ROOT_DIR = DOCS_DIR.parent
SECTORS_JSON = ROOT_DIR / "sectors_config.json"

# Palette (matching terminal theme, light paper background for crisp PDF reading)
C_DARK = (11, 18, 31)      # #0B121F
C_ACCENT = (2, 132, 199)   # #0284C7
C_SLATE = (71, 85, 105)    # #475569
C_BODY = (30, 41, 59)      # #1E293B
C_BG_BOX = (241, 245, 249) # #F1F5F9
C_BORDER = (203, 213, 225) # #CBD5E1
C_GREEN = (5, 150, 105)    # #059669


class QuantBookPDF(FPDF):
    def __init__(self, doc_title: str, doc_subtitle: str):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.doc_title = doc_title
        self.doc_subtitle = doc_subtitle
        self.set_auto_page_break(auto=True, margin=16)
        self.set_margins(15, 16, 15)

    def normalize_text(self, text: str) -> str:
        if not isinstance(text, str):
            text = str(text)
        replacements = {
            "\u2014": " - ",
            "\u2013": "-",
            "\u2018": "'",
            "\u2019": "'",
            "\u201c": '"',
            "\u201d": '"',
            "\u2192": "->",
            "\u20b9": "Rs. ",
            "\u00a0": " ",
        }
        for k, v in replacements.items():
            text = text.replace(k, v)
        return super().normalize_text(text.encode("latin-1", "replace").decode("latin-1"))

    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "B", 8)
        self.set_text_color(*C_SLATE)
        self.cell(90, 6, "ANTIGRAVITY QUANT RISK TERMINAL", align="L")
        self.cell(90, 6, self.doc_subtitle, align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*C_BORDER)
        self.line(15, 14, 195, 14)
        self.ln(4)

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-12)
        self.set_draw_color(*C_BORDER)
        self.line(15, 285, 195, 285)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(*C_SLATE)
        self.cell(0, 6, f"Page {self.page_no()}  |  8-Module & 8-Pillar QSS Edition", align="C")

    def add_cover(self, badge: str, title: str, subtitle: str, highlights: List[str]):
        self.add_page()
        # Dark hero header band
        self.set_fill_color(*C_DARK)
        self.rect(0, 0, 210, 118, style="F")
        # Accent stripe
        self.set_fill_color(*C_ACCENT)
        self.rect(0, 118, 210, 3, style="F")

        self.set_xy(18, 28)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(56, 189, 248)
        self.cell(0, 8, badge.upper(), new_x="LMARGIN", new_y="NEXT")

        self.set_x(18)
        self.set_font("Helvetica", "B", 24)
        self.set_text_color(255, 255, 255)
        self.multi_cell(174, 11, title)

        self.ln(4)
        self.set_x(18)
        self.set_font("Helvetica", "", 11.5)
        self.set_text_color(203, 213, 225)
        self.multi_cell(174, 6.5, subtitle)

        # Highlights panel
        self.set_xy(18, 138)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(*C_DARK)
        self.cell(0, 8, "What This Document Covers", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)
        for h in highlights:
            self.set_x(20)
            self.set_font("Helvetica", "B", 10)
            self.set_text_color(*C_ACCENT)
            self.cell(6, 6.5, ">")
            self.set_font("Helvetica", "", 10)
            self.set_text_color(*C_BODY)
            self.multi_cell(164, 6.5, h)
            self.ln(1.5)

        self.set_xy(18, 245)
        self.set_draw_color(*C_BORDER)
        self.line(18, 243, 192, 243)
        self.set_font("Helvetica", "", 9)
        self.set_text_color(*C_SLATE)
        self.multi_cell(
            174, 5.2,
            "Companion LaTeX Source: Included in docs/*.tex (Overleaf / MiKTeX ready)\n"
            "Repository: RAJA2004-design/antigravity-quant-risk-terminal\n"
            "Data Universe: 8 NSE Sectors | 78 Equities | NIFTY 50 (^NSEI) | Generated December 2026"
        )

    def chapter_heading(self, num: str, title: str):
        self.ln(3)
        self.set_fill_color(*C_BG_BOX)
        self.set_draw_color(*C_ACCENT)
        y = self.get_y()
        if y > 245:
            self.add_page()
            y = self.get_y()
        self.rect(15, y, 2.5, 11, style="F")
        self.set_fill_color(*C_ACCENT)
        self.rect(15, y, 2.5, 11, style="F")
        self.set_xy(20, y + 0.5)
        self.set_font("Helvetica", "B", 8.5)
        self.set_text_color(*C_ACCENT)
        self.cell(0, 4, num.upper(), new_x="LMARGIN", new_y="NEXT")
        self.set_x(20)
        self.set_font("Helvetica", "B", 14.5)
        self.set_text_color(*C_DARK)
        self.cell(0, 6.5, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(3)

    def subheading(self, title: str):
        if self.get_y() > 262:
            self.add_page()
        self.ln(1.5)
        self.set_font("Helvetica", "B", 10.5)
        self.set_text_color(*C_DARK)
        self.cell(0, 6, title, new_x="LMARGIN", new_y="NEXT")

    def body_text(self, text: str):
        self.set_font("Helvetica", "", 9.5)
        self.set_text_color(*C_BODY)
        self.multi_cell(0, 5.2, text)
        self.ln(1.5)

    def bullet(self, lead: str, text: str):
        if self.get_y() > 268:
            self.add_page()
        self.set_x(18)
        self.set_font("Helvetica", "B", 9.2)
        self.set_text_color(*C_ACCENT)
        self.cell(4, 5, "-")
        self.set_text_color(*C_DARK)
        full = f"{lead}: " if lead else ""
        self.write(5, full)
        self.set_font("Helvetica", "", 9.2)
        self.set_text_color(*C_BODY)
        self.multi_cell(0, 5, text)
        self.ln(0.5)

    def callout(self, title: str, lines: List[str], border_color=C_ACCENT):
        est_h = 9 + sum(max(1, len(l) // 85 + 1) * 4.8 for l in lines) + 3
        if self.get_y() + est_h > 276:
            self.add_page()
        x0, y0, w = 15, self.get_y(), 180
        self.set_fill_color(*C_BG_BOX)
        self.set_draw_color(*border_color)
        self.set_line_width(0.4)
        self.rect(x0, y0, w, est_h, style="DF")
        self.set_fill_color(*border_color)
        self.rect(x0, y0, 2, est_h, style="F")

        self.set_xy(x0 + 5, y0 + 2.5)
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(*border_color)
        self.cell(0, 5, title, new_x="LMARGIN", new_y="NEXT")

        self.set_font("Helvetica", "", 8.8)
        self.set_text_color(*C_BODY)
        for line in lines:
            self.set_x(x0 + 5)
            self.multi_cell(w - 9, 4.7, line)
        self.set_y(y0 + est_h + 3)

    def add_table(self, headers: List[str], rows: List[List[str]], col_widths: List[float]):
        if self.get_y() + 18 > 276:
            self.add_page()
        self.set_fill_color(*C_DARK)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 8.2)
        for h, cw in zip(headers, col_widths):
            self.cell(cw, 6.8, h, border=0, fill=True, align="L")
        self.ln()

        self.set_font("Helvetica", "", 8.0)
        for i, row in enumerate(rows):
            if self.get_y() > 272:
                self.add_page()
            if i % 2 == 0:
                self.set_fill_color(248, 250, 252)
            else:
                self.set_fill_color(255, 255, 255)
            self.set_text_color(*C_BODY)
            for val, cw in zip(row, col_widths):
                self.cell(cw, 5.8, str(val)[:46], border=0, fill=True, align="L")
            self.ln()
        self.ln(2.5)

    def add_formula_image(self, tex_lines: List[str], tmp_dir: str, name: str, height_mm: float = 16.0):
        path = os.path.join(tmp_dir, f"{name}.png")
        fig_h = max(0.75, 0.42 * len(tex_lines) + 0.25)
        fig, ax = plt.subplots(figsize=(7.6, fig_h), dpi=200)
        fig.patch.set_facecolor("#F8FAFC")
        ax.set_facecolor("#F8FAFC")
        ax.axis("off")
        n = len(tex_lines)
        for idx, tex in enumerate(tex_lines):
            y = 1.0 - (idx + 0.5) / n
            ax.text(0.5, y, tex, fontsize=11, ha="center", va="center", color="#0F172A")
        plt.tight_layout(pad=0.25)
        fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="#F8FAFC")
        plt.close(fig)

        if self.get_y() + height_mm + 4 > 275:
            self.add_page()
        self.image(path, x=17, w=176, h=height_mm)
        self.ln(2.5)


def make_architecture_diagram(tmp_dir: str) -> str:
    path = os.path.join(tmp_dir, "arch_pipeline.png")
    fig, ax = plt.subplots(figsize=(8.4, 4.4), dpi=200)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 52)
    ax.axis("off")

    def box(x, y, w, h, title, sub, fc="#0B121F", ec="#0284C7", tc="white", sc="#CBD5E1"):
        p = mpatches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.4",
            facecolor=fc, edgecolor=ec, linewidth=1.6
        )
        ax.add_patch(p)
        ax.text(x + w / 2, y + h * 0.62, title, ha="center", va="center",
                fontsize=8.2, fontweight="bold", color=tc)
        ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center",
                fontsize=6.4, color=sc)

    def arrow(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color="#0284C7", lw=1.6))

    ax.text(50, 49.2, "End-to-End 8-Module Quantitative Risk Terminal Pipeline",
            ha="center", va="center", fontsize=11, fontweight="bold", color="#0B121F")

    # Top row
    box(3, 33, 21, 12, "yfinance (NSE)", "2Y Daily OHLCV\n87 Tickers Batch")
    box(29, 33, 21, 12, "indian_markets.py", "OHLCV Alignment +\nSynthetic Fallback")
    box(55, 33, 21, 12, "quant_engine.py", "Modules 1-8 Engine\n+ NumPy Fallbacks")
    box(81, 33, 16, 12, "8-Pillar QSS", "Z-Scores, 0-100\nTiers 1-5")

    arrow(24.6, 39, 28.4, 39)
    arrow(50.6, 39, 54.4, 39)
    arrow(76.6, 39, 80.4, 39)

    # Middle row
    box(18, 17, 26, 11, "update_market_data.py", "Exports live JSON payloads\n& 36-pt SVG curves",
        fc="#F1F5F9", ec="#0284C7", tc="#0B121F", sc="#475569")
    box(56, 17, 26, 11, "terminal.py (CLI)", "--sector | --module 1..8|qss|all\nFormatted Tables & Verdict",
        fc="#F1F5F9", ec="#059669", tc="#0B121F", sc="#475569")

    arrow(65.5, 32.4, 34, 28.6)
    arrow(88, 32.4, 70, 28.6)

    # Bottom row
    box(5, 2.5, 27, 10, "market_data.json", "Latest OHLCV Quotes\n87 NSE Assets",
        fc="#FEF3C7", ec="#D97706", tc="#78350F", sc="#92400E")
    box(36.5, 2.5, 27, 10, "sectors_config.json", "8-Module Metrics, FEVD\nMatrices & Curves",
        fc="#FEF3C7", ec="#D97706", tc="#78350F", sc="#92400E")
    box(68, 2.5, 27, 10, "dashboard.html", "Zero-CDN HTML5/SVG UI\nSliders + Radar + CSV",
        fc="#E0F2FE", ec="#0284C7", tc="#0C4A6E", sc="#0369A1")

    arrow(27, 16.4, 19, 13.1)
    arrow(35, 16.4, 49, 13.1)
    arrow(64.1, 7.5, 67.4, 7.5)

    plt.tight_layout(pad=0.3)
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return path


def make_banking_chart(sectors: dict, tmp_dir: str) -> str:
    path = os.path.join(tmp_dir, "banking_qss_chart.png")
    bank = sectors.get("Banking", {})
    stocks = sorted(bank.get("stocks", []), key=lambda s: s.get("qssScore100", 50), reverse=True)
    names = [s["ticker"].replace(".NS", "") for s in stocks]
    scores = [s.get("qssScore100", 50) for s in stocks]
    colors = ["#0284C7" if sc >= 62 else "#059669" if sc >= 55 else "#D97706" if sc >= 45 else "#DC2626" for sc in scores]

    fig, ax = plt.subplots(figsize=(7.6, 3.3), dpi=200)
    y = np.arange(len(names))
    ax.barh(y, scores, color=colors, height=0.68)
    ax.axvline(50, color="#64748B", linestyle="--", linewidth=1.0, label="Neutral Baseline (50)")
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 85)
    ax.set_xlabel("8-Pillar QSS Score (0-100 Scale)", fontsize=8.5)
    ax.set_title("Real NSE Banking Sector Snapshot: 8-Pillar QSS Rankings", fontsize=10, fontweight="bold", color="#0B121F")
    for idx, sc in enumerate(scores):
        ax.text(sc + 1.0, idx, f"{sc:.1f}", va="center", fontsize=7.5, color="#1E293B", fontweight="bold")
    ax.legend(loc="lower right", fontsize=7.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout(pad=0.5)
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return path


def make_vol_drag_chart(tmp_dir: str) -> str:
    path = os.path.join(tmp_dir, "vol_drag_chart.png")
    fig, ax = plt.subplots(figsize=(7.2, 2.5), dpi=200)
    years = np.array([0, 1, 2])
    smooth = np.array([100.0, 112.0, 125.44])
    volatile = np.array([100.0, 150.0, 111.0])
    ax.plot(years, smooth, marker="o", lw=2.3, color="#059669", label="Stock A: +12% / +12% (Final: Rs. 125.44)")
    ax.plot(years, volatile, marker="s", lw=2.3, linestyle="--", color="#DC2626", label="Stock B: +50% / -26% (Final: Rs. 111.00)")
    for i in range(3):
        ax.text(years[i], smooth[i] + 3.5, f"{smooth[i]:.1f}", ha="center", fontsize=7.5, color="#059669", fontweight="bold")
        ax.text(years[i], volatile[i] - 7.0 if i == 2 else volatile[i] + 3.5, f"{volatile[i]:.1f}", ha="center", fontsize=7.5, color="#DC2626", fontweight="bold")
    ax.set_xticks(years)
    ax.set_xticklabels(["Start (Year 0)", "Year 1", "Year 2"], fontsize=8.5)
    ax.set_ylabel("Portfolio Value (Rs.)", fontsize=8.5)
    ax.set_ylim(92, 165)
    ax.set_title("Volatility Drag: Identical +12% Arithmetic Average, Different Compounded Wealth", fontsize=9.5, fontweight="bold", color="#0B121F")
    ax.legend(fontsize=7.5, loc="upper left")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout(pad=0.4)
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    return path


def build_concept_guide(sectors: dict, tmp_dir: str):
    pdf = QuantBookPDF("Concept Learning & Modelling Guide", "Learning & Econometric Modelling Guide")
    bank = sectors["Banking"]
    by_t = {s["ticker"]: s for s in bank["stocks"]}
    hdfc = by_t["HDFCBANK.NS"]
    icici = by_t["ICICIBANK.NS"]
    pnb = by_t["PNB.NS"]
    fed = by_t["FEDERALBNK.NS"]

    pdf.add_cover(
        badge="Detailed Learning & Modelling Handbook  |  PDF + LaTeX Source",
        title="Quantitative Finance, Risk Analytics\n& Econometric Modelling Guide",
        subtitle=(
            "Step-by-step explanations of market fundamentals (stocks, mutual funds, ETFs, NAV, SIP, "
            "compounding, return, risk, volatility drag) and deep econometric modelling for all 8 evaluation "
            "modules (GARCH/EGARCH/GJR-GARCH, CAPM, Hurst, Amihud, VAR/FEVD) plus 8-Pillar QSS."
        ),
        highlights=[
            "Part I: Finance & Indian Market Foundations (Stocks, Dividends, NSE/BSE, Indices, Mutual Funds vs. ETFs, NAV, SIP, Compounding, Rule of 72, Volatility Drag, OHLCV)",
            "Part II: All 8 Evaluation Modules — intuition, exact LaTeX derivations, interpretation rules, pitfalls, and real NSE Banking numbers",
            "Part III: Econometric Modelling Deep Dive (GARCH/GJR-GARCH/EGARCH, OLS/CAPM, R/S Hurst, VAR(p), Wold MA, Pesaran-Shin FEVD & SSI)",
            "Part IV: 8-Pillar QSS Multi-Factor Scoring, Z-score standardization, Banking QSS chart & 5-minute evaluation checklist",
        ],
    )

    # PART I - CHAPTER 1
    pdf.add_page()
    pdf.chapter_heading("Part I — Chapter 1", "Stocks, Exchanges & Market Indices")
    pdf.subheading("1.1 What Is a Stock (Share / Equity)?")
    pdf.body_text(
        "A stock (share/equity) is a legal unit of partial ownership in a company. If a company has 100 crore shares "
        "and you buy 1,000 shares, you own 0.0001% of its future profits and net assets. Returns come from two sources: "
        "(1) Capital Appreciation (selling higher than you bought), and (2) Dividends (cash profit distributions). "
        "This terminal uses adjusted close prices (auto_adjust=True) so dividends and splits are incorporated cleanly."
    )
    pdf.callout("Worked Example: Total Return of an NSE Share", [
        "Buy 10 shares of ICICIBANK.NS at Rs. 1,500 = Rs. 15,000 initial cost.",
        "1 year later: price = Rs. 1,674 + Rs. 10/share dividend -> Ending value = Rs. 16,740 + Rs. 100 = Rs. 16,840.",
        "Total profit = Rs. 1,840 -> Total Return = 1,840 / 15,000 = +12.27% (before brokerage & taxes)."
    ])

    pdf.subheading("1.2 NSE / BSE & Free-Float Market-Cap Indices")
    pdf.bullet("NSE (.NS) & BSE (.BO)", "Regulated Indian exchanges with T+1 settlement. This terminal tracks NSE tickers ending in '.NS'.")
    pdf.bullet("Market Index", "A weighted basket measuring overall market or sector health. Indian indices like NIFTY 50 use free-float market-cap weighting (larger, widely traded companies carry greater weight).")
    pdf.bullet("NIFTY 50 (^NSEI)", "50 of India's largest, most liquid equities — the benchmark for Beta, Alpha, Capture Ratios, and R-squared.")
    pdf.bullet("8 Sectoral Indices", "^NSEBANK, ^CNXIT, ^CNXPHARMA, ^CNXAUTO, ^CNXFMCG, ^CNXENERGY, ^CNXMETAL, and NIFTY_FIN_SERVICE.NS.")

    pdf.chapter_heading("Part I — Chapter 2", "Mutual Funds, ETFs, NAV, SIP & Compounding")
    pdf.subheading("2.1 What Is a Mutual Fund?")
    pdf.body_text(
        "A Mutual Fund pools money from thousands of investors into a single SEBI-regulated fund managed by professionals "
        "who invest in stocks, bonds, gold, or money-market instruments. Key types: Equity Funds (growth, higher volatility), "
        "Debt Funds (G-Secs/bonds, lower volatility), Hybrid Funds (mix of both), Active Funds (try to beat the index via Alpha), "
        "and Index Funds (passively replicate NIFTY 50 at very low cost). Direct plans omit distributor commissions, lowering the Expense Ratio."
    )
    pdf.add_table(
        ["Feature", "Direct Stock", "Mutual Fund", "ETF"],
        [
            ["Diversification", "Single company", "30-100+ holdings", "Tracks index basket"],
            ["Pricing / Trading", "Live intraday", "Once daily (EOD NAV)", "Live intraday"],
            ["Management", "Self-managed", "Professional manager", "Passive rule-based"],
            ["Expense Ratio", "0% (brokerage only)", "0.1% - 2.0% p.a.", "0.03% - 0.50% p.a."],
            ["Min Investment", "1 share price", "Rs. 100 - 500 SIP", "1 ETF unit"],
        ],
        [36, 44, 52, 48]
    )

    pdf.subheading("2.2 Net Asset Value (NAV)")
    pdf.add_formula_image([
        r"$\mathrm{NAV} = \frac{\mathrm{Total\ Assets} - \mathrm{Liabilities\ and\ Expenses}}{\mathrm{Total\ Units\ Outstanding}}$"
    ], tmp_dir, "f_nav", height_mm=12)
    pdf.callout("Worked Example: Mutual Fund NAV & Unit Allocation", [
        "A Banking Fund raises Rs. 1,00,00,000 (Rs. 1 Crore) and issues 1,00,000 units -> NAV = Rs. 100.00.",
        "You invest Rs. 25,000 -> you receive 250 units.",
        "After 1 year, holdings rise +18% to Rs. 1,18,00,000 minus Rs. 1,00,000 expenses -> New NAV = Rs. 117.00.",
        "Your value = 250 * 117 = Rs. 29,250 (+17.00% net return). Note: a Rs. 20 NAV is NOT cheaper than a Rs. 200 NAV!"
    ])

    pdf.subheading("2.3 SIP, Rupee Cost Averaging, Compounding & Rule of 72")
    pdf.body_text(
        "A SIP invests a fixed rupee amount at regular intervals (automatically buying more units when prices dip and fewer when prices rise). "
        "Compounding earns return on both principal and past profits. Rule of 72: doubling time in years ~= 72 / r% (at 12% p.a., ~6 years)."
    )
    pdf.add_formula_image([
        r"$FV_{\mathrm{lump}} = P(1+r)^t \qquad\qquad FV_{\mathrm{SIP}} = P\cdot\frac{(1+r_m)^n - 1}{r_m}(1+r_m)$"
    ], tmp_dir, "f_comp", height_mm=12)

    pdf.add_page()
    pdf.chapter_heading("Part I — Chapter 3", "Return, Risk, Volatility Drag & OHLCV")
    pdf.bullet("Return", "Percentage profit or loss over a holding period.")
    pdf.bullet("Risk", "Uncertainty of outcomes — measured by volatility, VaR/CVaR tail losses, drawdowns, and market Beta.")
    pdf.bullet("Risk-Free Rate (rf)", "Near-zero default return. Terminal uses India's 10Y G-Sec yield proxy: 6.50% p.a.")
    pdf.bullet("Diversification", "Combining imperfectly correlated stocks so firm-specific shocks cancel out, leaving only macro market risk.")
    pdf.bullet("OHLCV Data", "Daily Open (9:15 AM), High, Low, adjusted Close (3:30 PM), and Volume (shares traded).")

    vd_path = make_vol_drag_chart(tmp_dir)
    pdf.image(vd_path, x=17, w=176)
    pdf.ln(2)
    pdf.body_text(
        "Volatility Drag Rule: Compounded Return ~= Arithmetic Average - 0.5 * sigma^2. "
        "Even though Stock A (+12%, +12%) and Stock B (+50%, -26%) share the exact same +12% average, Stock B loses "
        "Rs. 14.44 per Rs. 100 invested purely due to wide swings."
    )

    # PART II: MODULE 1
    pdf.add_page()
    pdf.chapter_heading("Part II — Module 1", "Return Performance Analysis")
    pdf.body_text(
        "Module 1 (compute_module1_return_performance) tracks multi-horizon returns (1D, 1M=21d, 3M=63d, 6M=126d, 1Y=252d), "
        "Cumulative Return, CAGR, Annualized Mean Log Return, and Excess Return vs. NIFTY 50 and Sector Index. "
        "Log returns are preferred in econometric modelling because they are time-additive (multi-day log return = sum of daily log returns) "
        "and symmetric (+10% then -10% returns to the exact starting price)."
    )
    pdf.add_formula_image([
        r"$R_t = \frac{P_t}{P_{t-1}} - 1 \quad (\mathrm{Simple}) \qquad\qquad r_t = \ln\!\left(\frac{P_t}{P_{t-1}}\right) \quad (\mathrm{Log\ Return})$",
        r"$\mathrm{CAGR} = \left(\frac{P_T}{P_0}\right)^{252/(N-1)} - 1 \qquad\qquad \mathrm{Excess} = R_{\mathrm{cum,stock}} - R_{\mathrm{cum,bench}}$"
    ], tmp_dir, "f_m1", height_mm=19)
    pdf.callout("Real NSE Banking Snapshot (sectors_config.json)", [
        f"FEDERALBNK.NS : 1M={fed['ret1m']*100:+.2f}% | 3M={fed['ret3m']*100:+.2f}% | 1Y={fed['ret1y']*100:+.2f}% | 2Y CAGR={fed['cagr']*100:+.2f}%",
        f"PNB.NS        : 1M={pnb['ret1m']*100:+.2f}% | 3M={pnb['ret3m']*100:+.2f}% | 1Y={pnb['ret1y']*100:+.2f}% | 2Y CAGR={pnb['cagr']*100:+.2f}%",
        f"ICICIBANK.NS  : 1M={icici['ret1m']*100:+.2f}% | 3M={icici['ret3m']*100:+.2f}% | 1Y={icici['ret1y']*100:+.2f}% | 2Y CAGR={icici['cagr']*100:+.2f}%",
        f"HDFCBANK.NS   : 1M={hdfc['ret1m']*100:+.2f}% | 3M={hdfc['ret3m']*100:+.2f}% | 1Y={hdfc['ret1y']*100:+.2f}% | 2Y CAGR={hdfc['cagr']*100:+.2f}%",
    ], border_color=C_GREEN)

    # MODULE 2
    pdf.chapter_heading("Part II — Module 2", "Risk-Adjusted Performance Analysis")
    pdf.body_text(
        "Module 2 (compute_module2_risk_adjusted) answers: 'How much excess reward did the stock earn per unit of risk?' "
        "Sharpe penalizes all volatility; Sortino penalizes only downside volatility below rf; Calmar compares CAGR to worst crash; "
        "Treynor divides by market Beta; Information Ratio measures active consistency vs. NIFTY 50; Omega compares total gains vs. losses above rf."
    )
    pdf.add_formula_image([
        r"$\mathrm{Sharpe}=\frac{\mu_{\mathrm{ann}}-r_f}{\sigma_{\mathrm{ann}}} \qquad \mathrm{Sortino}=\frac{\mu_{\mathrm{ann}}-r_f}{\sigma_{\mathrm{down}}} \qquad \mathrm{Calmar}=\frac{\mathrm{CAGR}}{|\mathrm{MDD}|}$",
        r"$\mathrm{Treynor}=\frac{\mu_{\mathrm{ann}}-r_f}{\beta} \qquad \mathrm{IR}=\frac{252\,\overline{r_i-r_m}}{\sqrt{252}\,\mathrm{std}(r_i-r_m)} \qquad \Omega=\frac{\sum\max(r_t-r_f/252,0)}{\sum\max(r_f/252-r_t,0)}$"
    ], tmp_dir, "f_m2", height_mm=20)
    pdf.add_table(
        ["Ticker", "Sharpe", "Sortino", "Calmar", "Treynor", "Info Ratio", "Omega"],
        [
            ["FEDERALBNK", f"{fed['sharpe']:.2f}", f"{fed['sortino']:.2f}", f"{fed['calmar']:.2f}", f"{fed['treynor']:.3f}", f"{fed['infoRatio']:.2f}", f"{fed['omega']:.2f}"],
            ["PNB", f"{pnb['sharpe']:.2f}", f"{pnb['sortino']:.2f}", f"{pnb['calmar']:.2f}", f"{pnb['treynor']:.3f}", f"{pnb['infoRatio']:.2f}", f"{pnb['omega']:.2f}"],
            ["ICICIBANK", f"{icici['sharpe']:.2f}", f"{icici['sortino']:.2f}", f"{icici['calmar']:.2f}", f"{icici['treynor']:.3f}", f"{icici['infoRatio']:.2f}", f"{icici['omega']:.2f}"],
            ["HDFCBANK", f"{hdfc['sharpe']:.2f}", f"{hdfc['sortino']:.2f}", f"{hdfc['calmar']:.2f}", f"{hdfc['treynor']:.3f}", f"{hdfc['infoRatio']:.2f}", f"{hdfc['omega']:.2f}"],
        ],
        [34, 24, 24, 24, 24, 25, 25]
    )

    # MODULE 3
    pdf.chapter_heading("Part II — Module 3", "Downside Risk Analysis")
    pdf.body_text(
        "Module 3 (compute_module3_downside_risk) measures worst-case loss behavior. Parametric VaR assumes a bell curve, "
        "while Historical VaR reads real empirical percentiles. Because VaR ignores how extreme losses get past the cutoff, "
        "CVaR (Expected Shortfall) computes the AVERAGE loss inside the worst 5% tail — the standard preferred by Basel III."
    )
    pdf.add_formula_image([
        r"$\mathrm{VaR}_{95\%}^{\mathrm{param}} = -(\mu_d + z_{0.05}\sigma_d), \qquad \mathrm{CVaR}_{95\%} = -\mathbb{E}[\,r_t \mid r_t \leq -\mathrm{VaR}_{95\%}^{\mathrm{hist}}\,]$",
        r"$DD_t = \frac{W_t - \max_{s\leq t} W_s}{\max_{s\leq t} W_s}, \qquad \mathrm{Ulcer\ Index} = \sqrt{\frac{1}{T}\sum_{t=1}^{T} DD_t^2}$"
    ], tmp_dir, "f_m3", height_mm=19)
    pdf.callout("Rupee Loss Translation: Rs. 5,00,000 Invested in PNB.NS", [
        f"Parametric VaR 95% = {pnb['var95']*100:.2f}%  -> Rs. {500000*pnb['var95']:,.0f} normal 1-day worst-case cutoff.",
        f"Historical VaR 99% = {pnb['histVar99']*100:.2f}%  -> Rs. {500000*pnb['histVar99']:,.0f} (1-in-100 day loss cutoff).",
        f"CVaR 95%           = {pnb['cvar95']*100:.2f}%  -> Rs. {500000*pnb['cvar95']:,.0f} avg loss inside worst 5% tail.",
        f"Max Drawdown       = {pnb['maxDrawdown']*100:.2f}% -> Rs. {500000*abs(pnb['maxDrawdown']):,.0f} peak-to-trough drop."
    ], border_color=(217, 119, 6))

    # MODULE 4 + GARCH MODELLING
    pdf.add_page()
    pdf.chapter_heading("Part II & III — Module 4", "Volatility Analysis & GARCH / GJR-GARCH / EGARCH Modelling")
    pdf.body_text(
        "Real markets exhibit volatility clustering: calm periods follow calm periods and turbulent crashes cluster together. "
        "Module 4 blends three estimators: (1) Close-to-close Historical Vol, (2) Parkinson (1980) High-Low range volatility "
        "(captures intraday whipsaws), and (3) GJR-GARCH(1,1,1) conditional heteroskedasticity modelling."
    )
    pdf.add_formula_image([
        r"$\sigma_{\mathrm{Parkinson}}=\sqrt{\frac{252}{4\ln 2}\cdot\frac{1}{T}\sum_{t=1}^{T}\left[\ln\!\left(\frac{H_t}{L_t}\right)\right]^2}$",
        r"$\mathrm{GARCH(1,1)}:\ \sigma_t^2 = \omega + \alpha\varepsilon_{t-1}^2 + \beta\sigma_{t-1}^2 \qquad (P=\alpha+\beta)$",
        r"$\mathrm{GJR-GARCH}:\ \sigma_t^2 = \omega + (\alpha + \gamma \mathbb{I}_{\varepsilon_{t-1}<0})\varepsilon_{t-1}^2 + \beta\sigma_{t-1}^2 \qquad (P=\alpha+\beta+\gamma/2)$",
        r"$\mathrm{EGARCH}:\ \ln(\sigma_t^2) = \omega + \alpha(|z_{t-1}| - \mathbb{E}|z|) + \gamma z_{t-1} + \beta\ln(\sigma_{t-1}^2) \qquad T_{1/2}=\frac{\ln(0.5)}{\ln(P)}$"
    ], tmp_dir, "f_m4", height_mm=28)
    pdf.bullet("Good vs. Bad News (GJR Leverage gamma)", "Positive gamma means negative return shocks raise tomorrow's variance MORE than equal-sized rallies: impact = alpha + gamma vs. alpha.")
    pdf.bullet("Persistence (P) & Half-Life", "Measures how slowly volatility spikes fade. P = 0.8988 (PNB) fades halfway in 6.5 days; P = 0.9924 (HDFCBANK) persists for 90.8 days.")
    pdf.bullet("Multi-Step Term Forecast", "E[sigma^2_{t+h}] = sigma_bar^2 + P^h * (sigma_t^2 - sigma_bar^2), where sigma_bar^2 = omega / (1 - P).")
    pdf.add_table(
        ["Ticker", "Hist Vol", "Parkinson Vol", "GJR Gamma", "Persistence (P)", "Half-Life (Days)"],
        [
            ["HDFCBANK", f"{hdfc['annVol']*100:.2f}%", f"{hdfc['parkinsonVol']*100:.2f}%", f"{hdfc['gamma']:+.4f}", f"{hdfc['persistence']:.4f}", f"{hdfc['halfLife']:.1f}"],
            ["ICICIBANK", f"{icici['annVol']*100:.2f}%", f"{icici['parkinsonVol']*100:.2f}%", f"{icici['gamma']:+.4f}", f"{icici['persistence']:.4f}", f"{icici['halfLife']:.1f}"],
            ["PNB", f"{pnb['annVol']*100:.2f}%", f"{pnb['parkinsonVol']*100:.2f}%", f"{pnb['gamma']:+.4f}", f"{pnb['persistence']:.4f}", f"{pnb['halfLife']:.1f}"],
            ["FEDERALBNK", f"{fed['annVol']*100:.2f}%", f"{fed['parkinsonVol']*100:.2f}%", f"{fed['gamma']:+.4f}", f"{fed['persistence']:.4f}", f"{fed['halfLife']:.1f}"],
        ],
        [32, 28, 30, 28, 32, 30]
    )

    # MODULE 5
    pdf.chapter_heading("Part II & III — Module 5", "Market Sensitivity: CAPM Regression & Capture Ratios")
    pdf.body_text(
        "Estimates the OLS regression r_{i,t} = alpha_d + beta_i * r_{m,t} + eps_{i,t} against NIFTY 50 (^NSEI) "
        "and separately against the Sector Index. Also splits market days into Bull (r_m > 0) and Bear (r_m < 0) "
        "regimes to compute Upside Capture, Downside Capture, Capture Spread, Bull Beta, and Bear Beta."
    )
    pdf.add_formula_image([
        r"$\beta_i = \frac{\mathrm{Cov}(r_i, r_m)}{\mathrm{Var}(r_m)} \qquad\qquad \alpha_i = R_i - [\,r_f + \beta_i(R_m - r_f)\,]$",
        r"$\mathrm{UpCap} = \frac{\mathbb{E}[r_i \mid r_m>0]}{\mathbb{E}[r_m \mid r_m>0]}\times 100\%, \qquad \mathrm{DownCap} = \frac{\mathbb{E}[r_i \mid r_m<0]}{\mathbb{E}[r_m \mid r_m<0]}\times 100\%$"
    ], tmp_dir, "f_m5", height_mm=19)
    pdf.add_table(
        ["Ticker", "Beta NIFTY", "Jensen Alpha", "Up Capture", "Down Capture", "Capture Spread"],
        [
            ["FEDERALBNK", f"{fed['betaNifty']:.2f}x", f"{fed['jensenAlpha']*100:+.2f}%", f"{fed['upsideCapture']:.1f}%", f"{fed['downsideCapture']:.1f}%", f"{fed['captureSpread']:+.1f}%"],
            ["PNB", f"{pnb['betaNifty']:.2f}x", f"{pnb['jensenAlpha']*100:+.2f}%", f"{pnb['upsideCapture']:.1f}%", f"{pnb['downsideCapture']:.1f}%", f"{pnb['captureSpread']:+.1f}%"],
            ["ICICIBANK", f"{icici['betaNifty']:.2f}x", f"{icici['jensenAlpha']*100:+.2f}%", f"{icici['upsideCapture']:.1f}%", f"{icici['downsideCapture']:.1f}%", f"{icici['captureSpread']:+.1f}%"],
            ["HDFCBANK", f"{hdfc['betaNifty']:.2f}x", f"{hdfc['jensenAlpha']*100:+.2f}%", f"{hdfc['upsideCapture']:.1f}%", f"{hdfc['downsideCapture']:.1f}%", f"{hdfc['captureSpread']:+.1f}%"],
        ],
        [32, 28, 30, 30, 30, 30]
    )

    # MODULE 6
    pdf.add_page()
    pdf.chapter_heading("Part II & III — Module 6", "Stability, Tail Shape & R/S Hurst Modelling")
    pdf.body_text(
        "Measures whether returns are dependable across time: Daily/Monthly Win Rates, Rolling 63D Consistency, "
        "Rolling Sharpe Std (lower = steadier), Skewness (asymmetry of returns), Excess Kurtosis (fat tails vs. normal = 0), "
        "Gain-to-Pain Ratio, and the Rescaled Range (R/S) Hurst Exponent H across lags [8, 16, 32, 64, 128]."
    )
    pdf.add_formula_image([
        r"$\mathrm{Skew} = \frac{\mathbb{E}[(r_t-\mu)^3]}{\sigma^3}, \qquad \mathrm{Kurt}_{\mathrm{ex}} = \frac{\mathbb{E}[(r_t-\mu)^4]}{\sigma^4} - 3, \qquad \mathbb{E}[R(\tau)/S(\tau)] \propto \tau^H$"
    ], tmp_dir, "f_m6", height_mm=14)
    pdf.bullet("Hurst Interpretation", "H ~= 0.50 random walk; H > 0.50 persistent trending (e.g., FEDERALBNK = 0.605); H < 0.50 mean-reverting.")
    pdf.add_table(
        ["Ticker", "Daily Win", "63D Consist", "Roll Sharpe Std", "Hurst (H)", "Gain/Pain", "Skew"],
        [
            ["FEDERALBNK", f"{fed['dailyWinRate']:.1f}%", f"{fed['consistency63d']:.1f}%", f"{fed['rollingSharpeStd']:.2f}", f"{fed['hurst']:.3f}", f"{fed['gainToPain']:.3f}", f"{fed['skewness']:.2f}"],
            ["PNB", f"{pnb['dailyWinRate']:.1f}%", f"{pnb['consistency63d']:.1f}%", f"{pnb['rollingSharpeStd']:.2f}", f"{pnb['hurst']:.3f}", f"{pnb['gainToPain']:.3f}", f"{pnb['skewness']:.2f}"],
            ["ICICIBANK", f"{icici['dailyWinRate']:.1f}%", f"{icici['consistency63d']:.1f}%", f"{icici['rollingSharpeStd']:.2f}", f"{icici['hurst']:.3f}", f"{icici['gainToPain']:.3f}", f"{icici['skewness']:.2f}"],
            ["HDFCBANK", f"{hdfc['dailyWinRate']:.1f}%", f"{hdfc['consistency63d']:.1f}%", f"{hdfc['rollingSharpeStd']:.2f}", f"{hdfc['hurst']:.3f}", f"{hdfc['gainToPain']:.3f}", f"{hdfc['skewness']:.2f}"],
        ],
        [30, 24, 26, 28, 24, 24, 24]
    )

    # MODULE 7
    pdf.chapter_heading("Part II — Module 7", "Liquidity & Trading Activity Analysis")
    pdf.body_text(
        "Evaluates execution ease and market impact: 20D/63D Average Daily Volume (ADV), Average Daily Turnover (Rs. Cr), "
        "Relative Volume (RVOL = 5D / 63D avg), Volume CV, High-Low Spread Proxy (%), and Amihud Illiquidity Ratio "
        "(price move per crore traded — lower means deeper institutional liquidity)."
    )
    pdf.add_formula_image([
        r"$\mathrm{Turnover\ (Cr)}=\frac{C_t\cdot V_t}{10^7} \qquad \mathrm{RVOL}=\frac{\overline{V}_{5\mathrm{D}}}{\overline{V}_{63\mathrm{D}}} \qquad \mathrm{Amihud}=\mathrm{mean}\!\left(\frac{|r_t|}{\mathrm{Turnover}_t^{\mathrm{Cr}}}\right)\times 10^3$"
    ], tmp_dir, "f_m7", height_mm=13)
    pdf.add_table(
        ["Ticker", "Turnover (Rs. Cr)", "RVOL (5D/63D)", "Amihud", "HL Spread %"],
        [
            ["HDFCBANK", f"Rs. {hdfc['avgTurnoverCr']:.1f}", f"{hdfc['rvol']:.2f}x", f"{hdfc['amihud']:.4f}", f"{hdfc['hlSpreadPct']:.2f}%"],
            ["ICICIBANK", f"Rs. {icici['avgTurnoverCr']:.1f}", f"{icici['rvol']:.2f}x", f"{icici['amihud']:.4f}", f"{icici['hlSpreadPct']:.2f}%"],
            ["PNB", f"Rs. {pnb['avgTurnoverCr']:.1f}", f"{pnb['rvol']:.2f}x", f"{pnb['amihud']:.4f}", f"{pnb['hlSpreadPct']:.2f}%"],
            ["FEDERALBNK", f"Rs. {fed['avgTurnoverCr']:.1f}", f"{fed['rvol']:.2f}x", f"{fed['amihud']:.4f}", f"{fed['hlSpreadPct']:.2f}%"],
        ],
        [36, 40, 34, 34, 36]
    )

    # MODULE 8 + VAR / FEVD MODELLING
    pdf.add_page()
    pdf.chapter_heading("Part II & III — Module 8", "Systematic Risk, VAR(p) & Generalized FEVD Spillover")
    pdf.body_text(
        "Splits total risk into Systematic (market-driven via NIFTY 50) and Idiosyncratic (company-specific). "
        "To measure contagion across stocks simultaneously, Module 8 fits a Vector Autoregression VAR(p) on GJR-GARCH "
        "conditional volatilities (with a pure NumPy ridge-regularized fallback if statsmodels fails), computes Wold "
        "moving-average matrices Phi_h, and evaluates order-invariant Pesaran-Shin (1998) Generalized FEVD at H=10 days."
    )
    pdf.add_formula_image([
        r"$\sigma_i^2 = \beta_i^2 \sigma_m^2\ (\mathrm{Systematic}) + \sigma_{\varepsilon_i}^2\ (\mathrm{Idiosyncratic}) \qquad R^2 = \frac{\beta_i^2\sigma_m^2}{\sigma_i^2}$",
        r"$\mathbf{Y}_t = \mathbf{c} + \sum_{k=1}^{p}\mathbf{A}_k\mathbf{Y}_{t-k} + \mathbf{u}_t, \qquad \Phi_0=\mathbf{I}, \qquad \Phi_h=\sum_{j=1}^{\min(h,p)}\Phi_{h-j}\mathbf{A}_j$",
        r"$\theta_{ij}(H) = \frac{\sigma_{jj}^{-1}\sum_{h=0}^{H-1}(\mathbf{e}_i^\top \Phi_h\Sigma_u\mathbf{e}_j)^2}{\sum_{h=0}^{H-1}(\mathbf{e}_i^\top \Phi_h\Sigma_u\Phi_h^\top\mathbf{e}_i)}, \qquad \mathrm{SSI}=\frac{1}{K}\sum_{i=1}^K\sum_{j\neq i}\tilde{\theta}_{ij}(H)$"
    ], tmp_dir, "f_m8", height_mm=25)
    pdf.add_table(
        ["Ticker", "Market R2", "Systematic %", "Idiosyncratic %", "FEVD To", "FEVD From", "Net"],
        [
            ["HDFCBANK", f"{hdfc['marketR2']:.3f}", f"{hdfc['systematicPct']:.1f}%", f"{hdfc['idiosyncraticPct']:.1f}%", f"{hdfc['fevdTo']:.1f}%", f"{hdfc['fevdFrom']:.1f}%", f"{hdfc['fevdNet']:+.1f}%"],
            ["ICICIBANK", f"{icici['marketR2']:.3f}", f"{icici['systematicPct']:.1f}%", f"{icici['idiosyncraticPct']:.1f}%", f"{icici['fevdTo']:.1f}%", f"{icici['fevdFrom']:.1f}%", f"{icici['fevdNet']:+.1f}%"],
            ["PNB", f"{pnb['marketR2']:.3f}", f"{pnb['systematicPct']:.1f}%", f"{pnb['idiosyncraticPct']:.1f}%", f"{pnb['fevdTo']:.1f}%", f"{pnb['fevdFrom']:.1f}%", f"{pnb['fevdNet']:+.1f}%"],
            ["FEDERALBNK", f"{fed['marketR2']:.3f}", f"{fed['systematicPct']:.1f}%", f"{fed['idiosyncraticPct']:.1f}%", f"{fed['fevdTo']:.1f}%", f"{fed['fevdFrom']:.1f}%", f"{fed['fevdNet']:+.1f}%"],
        ],
        [30, 24, 27, 29, 24, 24, 22]
    )

    # PART IV: QSS & CHECKLIST
    pdf.chapter_heading("Part IV — QSS", "8-Pillar Quantitative Security Scoring & Checklist")
    pdf.body_text(
        "Cross-sectional Z-scores put all 8 modules on the same unitless scale (standard deviations from sector mean). "
        "Weighted Z-scores map cleanly to a 0-100 score (50 = average), dynamically adjustable via sliders in dashboard.html."
    )
    pdf.add_formula_image([
        r"$Z_k = \frac{F_k - \mu_k}{\sigma_k}, \qquad \mathrm{QSS}_Z = \frac{\sum_{k=1}^{8} w_k Z_k}{\sum_{k=1}^{8} w_k}, \qquad \mathrm{QSS}_{100} = \mathrm{clip}(50 + 18\cdot\mathrm{QSS}_Z,\; 5,\; 99)$"
    ], tmp_dir, "f_qss", height_mm=14)
    pdf.add_table(
        ["Pillar", "Default Wt", "Raw Composite Formula (before Z-scoring)"],
        [
            ["1. Return Performance", "15%", "0.6*CAGR + 0.4*Ret_3M"],
            ["2. Risk-Adjusted Performance", "20%", "0.5*Sharpe + 0.3*Sortino + 0.2*Calmar"],
            ["3. Downside Risk Protection", "15%", "-0.6*CVaR_95 - 0.4*|MaxDD|"],
            ["4. Volatility Resilience", "10%", "-0.6*Persistence_GJR - 0.4*HistVol"],
            ["5. Market Sensitivity", "15%", "0.6*JensenAlpha + 0.4*(CaptureSpread/100)"],
            ["6. Stability & Consistency", "10%", "0.6*(Consist_63D/100) - 0.4*RollSharpeStd"],
            ["7. Liquidity & Activity", "10%", "0.6*ln(1+Turnover_Cr) - 0.4*Amihud"],
            ["8. Idiosyncratic Independence", "5%", "0.6*(Idio%/100) - 0.4*(FEVD_From/100)"],
        ],
        [58, 24, 98]
    )

    chart_path = make_banking_chart(sectors, tmp_dir)
    if pdf.get_y() + 80 > 276:
        pdf.add_page()
    pdf.image(chart_path, x=15, w=180)
    pdf.ln(2)
    pdf.callout("5-Minute Practical Evaluation Checklist (Any NSE Stock)", [
        "1. Start with QSS Score (0-100) & Conviction Tier — prioritize Tier 1 / Tier 2 leaders.",
        "2. Check Modules 1 & 2: Is CAGR positive and Sharpe beating the 6.5% RBI G-Sec hurdle?",
        "3. Stress-test Module 3: Can you tolerate the historical Max Drawdown and 95% CVaR in rupees?",
        "4. Check Modules 4 & 5: Is volatility persistence reasonable and Upside Capture > Downside Capture?",
        "5. Check Modules 6, 7 & 8: 63D Consistency > 55%, sufficient Rs. Cr turnover, and desired Idio %."
    ], border_color=C_GREEN)

    out_pdf = DOCS_DIR / "Concept_Learning_Guide.pdf"
    pdf.output(str(out_pdf))
    print(f"[OK] Generated {out_pdf}")


def build_architecture_pdf(tmp_dir: str):
    pdf = QuantBookPDF("Project Architecture & Workflow", "Project Architecture & Workflow")
    pdf.add_cover(
        badge="Engineering Blueprint  |  PDF + LaTeX Source",
        title="Antigravity Quant Risk Terminal:\nProject Architecture & Workflow",
        subtitle=(
            "Complete technical documentation explaining how every module, data pipeline, "
            "pure NumPy fallback, JSON schema, CLI command, and zero-dependency SVG dashboard works."
        ),
        highlights=[
            "End-to-End OHLCV Pipeline Diagram (yfinance -> indian_markets -> quant_engine -> JSON -> CLI/Dashboard)",
            "File-by-File Codebase Responsibilities across all Python, HTML/SVG, React, and test modules",
            "Resilience Engineering: Synthetic OHLCV fallback, GARCH recursion fallback, and Ridge VAR/FEVD engine",
            "JSON Telemetry Schemas (market_data.json & sectors_config.json) + Operational Quick-Start Commands",
        ],
    )

    pdf.add_page()
    pdf.chapter_heading("Chapter 1", "End-to-End Architecture & Workflow")
    pdf.body_text(
        "The terminal is structured around a single econometric core (quant_engine.py) fed by a unified OHLCV ingestion "
        "layer (indian_markets.py). Both the interactive CLI and the offline-safe browser dashboard consume identical "
        "8-module calculations and 8-pillar QSS scores."
    )
    diag_path = make_architecture_diagram(tmp_dir)
    pdf.image(diag_path, x=15, w=180)
    pdf.ln(3)

    pdf.subheading("Step-by-Step Execution Flow")
    pdf.bullet("1. Batch Ingestion", "update_market_data.py fetches 2Y daily OHLCV for all 87 unique NSE tickers in one yfinance call.")
    pdf.bullet("2. Universe & Fallback", "indian_markets.py aligns Close/High/Low/Volume and fills missing/delisted symbols (e.g., TATAMOTORS.NS, LTIM.NS) with factor-aligned synthetic OHLCV so zero stocks drop out.")
    pdf.bullet("3. 8-Module Pipeline", "run_sector_pipeline() executes Modules 1 through 8 sequentially, reusing log returns and GJR-GARCH conditional volatilities.")
    pdf.bullet("4. 8-Pillar QSS", "compute_qss_8pillar() computes cross-sectional Z-scores, 0-100 scores, and Tiers 1-5.")
    pdf.bullet("5. Assessment Verdict", "generate_consolidated_industry_assessment() outputs OVERWEIGHT / NEUTRAL / UNDERWEIGHT with rationale.")
    pdf.bullet("6. JSON Serialization", "Exports market_data.json (quotes) and sectors_config.json (metrics, FEVD matrix, 36-pt curves).")
    pdf.bullet("7. Presentation", "Consumed by terminal.py (CLI) and dashboard.html (zero-CDN HTML5/JS/SVG via launch_dashboard.py).")

    pdf.chapter_heading("Chapter 2", "File-by-File Responsibilities")
    pdf.add_table(
        ["File", "Role & Key Functions"],
        [
            ["indian_markets.py", "8-sector NSE taxonomy (78 stocks), fetch_indian_market_ohlcv(), synthetic fallback."],
            ["quant_engine.py", "Modules 1-8, _fit_numpy_garch11(), _fit_numpy_var(), compute_qss_8pillar()."],
            ["update_market_data.py", "Single batch 2Y OHLCV download & JSON exporter for all 8 sectors."],
            ["terminal.py", "CLI supporting --sector, --module 1..8|qss|all, --rf, --list-sectors."],
            ["dashboard.html", "Zero-CDN HTML5/JS/SVG UI: Overview & QSS Scorecard + 8-Module Lab + CSV."],
            ["App.jsx", "Synchronized React component mirror of the 8-module & QSS workspace."],
            ["launch_dashboard.py", "Lightweight Python HTTP server on port 8000 opening dashboard.html."],
            ["run_dashboard.bat", "Windows one-click batch launcher invoking launch_dashboard.py."],
            ["test_quant_engine.py", "Unit & integration tests covering Modules 1-8, QSS, and NumPy fallbacks."],
            ["docs/", "Overleaf .tex sources, compiled .pdf books, and generate_docs.py."],
        ],
        [44, 136]
    )

    pdf.add_page()
    pdf.chapter_heading("Chapter 3", "Resilience & Pure NumPy Fallbacks")
    pdf.bullet("Delisted / Missing Tickers", "Any ticker missing from yfinance is synthesized with factor-correlated drift/volatility/volume matched to the exact real trading date index.")
    pdf.bullet("GARCH Optimizer Fallback", "When 'arch' is unavailable or SLSQP fails to converge, _fit_numpy_garch11() runs analytical GJR variance recursion with closed-form mean-reverting forecasts.")
    pdf.bullet("VAR / FEVD Fallback", "When 'statsmodels' is unavailable or returns are collinear, _fit_numpy_var() fits ridge-regularized OLS VAR(p) and computes Pesaran-Shin (1998) Generalized FEVD.")
    pdf.bullet("Offline Dashboard Rendering", "dashboard.html uses zero external CDN scripts (no unpkg React/Babel runtime), preventing blank-screen crashes offline or behind firewalls.")

    pdf.chapter_heading("Chapter 4", "Telemetry JSON Schemas")
    pdf.callout("market_data.json", [
        "metadata: { title, last_updated, status, total_assets (87), benchmark (^NSEI), supported_sectors }",
        "quotes[ticker]: { ticker, price, change_pct, prev_close, day_high, day_low, volume, last_updated }"
    ])
    pdf.callout("sectors_config.json", [
        "Sector summary: baseAlpha, baseBeta, corrNifty, secCagr, secSharpe, secMdd, avgConsistency, avgTurnoverCr, avgSysShare, ssi, verdict, rationale",
        "Chart & network payloads: indexCurve (36 pts), niftyCurve (36 pts), fevdMatrix { assets[], rows[][] }",
        "stocks[]: Every metric from Modules 1-8, QSS scores/ranks/tiers, plus normCurve, drawdownCurve, condVolCurve, rolling63dCurve, vol20dRvol"
    ])

    pdf.chapter_heading("Chapter 5", "Operations Quick Reference")
    pdf.callout("Common Commands", [
        "python update_market_data.py                 # Refresh 2Y OHLCV & recompute all 8 modules",
        "python launch_dashboard.py                   # Serve dashboard at http://localhost:8000/dashboard.html",
        "python terminal.py --sector Banking --module all   # Full CLI evaluation (1-8, qss, or all)",
        "python -m unittest test_quant_engine.py -v   # Run automated test suite",
        "python docs/generate_docs.py                 # Regenerate both PDF books from latest data",
    ], border_color=C_GREEN)

    out_pdf = DOCS_DIR / "Project_Architecture_Workflow.pdf"
    pdf.output(str(out_pdf))
    print(f"[OK] Generated {out_pdf}")


def main():
    sectors = json.loads(SECTORS_JSON.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp_dir:
        build_concept_guide(sectors, tmp_dir)
        build_architecture_pdf(tmp_dir)
    print("[SUCCESS] Both PDF books generated successfully in docs/!")


if __name__ == "__main__":
    main()
