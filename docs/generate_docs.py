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


def build_concept_guide(sectors: dict, tmp_dir: str):
    pdf = QuantBookPDF("Concept Learning Guide", "Concept Learning Guide (8 Modules + QSS)")
    bank = sectors["Banking"]
    by_t = {s["ticker"]: s for s in bank["stocks"]}
    hdfc = by_t["HDFCBANK.NS"]
    icici = by_t["ICICIBANK.NS"]
    pnb = by_t["PNB.NS"]
    fed = by_t["FEDERALBNK.NS"]

    pdf.add_cover(
        badge="Learning Handbook  |  PDF + LaTeX Source",
        title="Quantitative Finance & Risk Analytics:\nConcept Learning Guide",
        subtitle=(
            "A complete beginner-to-institutional guide covering core market concepts "
            "(stocks, mutual funds, ETFs, NAV, return, risk, compounding) and every metric "
            "inside Modules 1-8 and the 8-Pillar QSS scoring system with real NSE worked examples."
        ),
        highlights=[
            "Part I: Finance & Indian Market Foundations (Stocks, Exchanges, NIFTY 50, Mutual Funds, ETFs, NAV, SIP, Return vs. Risk, Diversification, OHLCV)",
            "Part II: All 8 Evaluation Modules — exact formulas, intuition, small toy examples, and real Banking NSE numbers",
            "Part III: 8-Pillar Quantitative Security Scoring (QSS) — Z-scores, weights, 0-100 scale, conviction tiers, and real ranking chart",
        ],
    )

    # PART I: BASICS
    pdf.add_page()
    pdf.chapter_heading("Part I — Chapter 1", "Finance & Indian Market Foundations")

    pdf.subheading("1.1 What Is a Stock (Share / Equity)?")
    pdf.body_text(
        "A stock represents a tiny ownership slice of a company. When you buy a share on the National Stock Exchange (NSE), "
        "you earn returns in two ways: (1) Capital Appreciation (selling at a higher price than you bought), and "
        "(2) Dividends (cash profits shared with owners). NSE tickers in this project end with '.NS'."
    )
    pdf.callout("Small Example: Buying a Share", [
        "Buy 10 shares of ICICIBANK.NS at Rs. 1,500 = Rs. 15,000 invested.",
        "If the price rises to Rs. 1,674, your holding is worth Rs. 16,740 (+Rs. 1,740 profit, or +11.60% before taxes/dividends)."
    ])

    pdf.subheading("1.2 Exchanges, NIFTY 50 & Sectoral Indices")
    pdf.bullet("NSE / BSE", "Regulated Indian stock exchanges where shares trade electronically.")
    pdf.bullet("Market Index", "A weighted basket of stocks measuring the health of a market or industry.")
    pdf.bullet("NIFTY 50 (^NSEI)", "50 of India's largest, most liquid companies — the main market benchmark in this terminal.")
    pdf.bullet("Sectoral Indices", "^NSEBANK, ^CNXIT, ^CNXPHARMA, ^CNXAUTO, ^CNXFMCG, ^CNXENERGY, ^CNXMETAL, and NIFTY_FIN_SERVICE.NS.")

    pdf.subheading("1.3 What Is a Mutual Fund? (vs. ETF vs. Direct Stock)")
    pdf.body_text(
        "A Mutual Fund pools money from thousands of investors and hires a professional manager to invest in a diversified "
        "basket of stocks or bonds. You buy/sell mutual fund units once per day at the end-of-day Net Asset Value (NAV). "
        "An ETF (Exchange-Traded Fund) holds a similar basket (often an index like NIFTY 50) but trades live on the exchange."
    )
    pdf.callout("Small Example: Mutual Fund & NAV", [
        "A fund collects Rs. 1 Crore (Rs. 1,00,00,000) and issues 1,00,000 units.",
        "NAV = (Total Assets - Liabilities) / Total Units = Rs. 100 per unit.",
        "Invest Rs. 10,000 -> you get 100 units. If stocks rise 15%, NAV becomes Rs. 115 and your value grows to Rs. 11,500."
    ])

    pdf.subheading("1.4 SIP & Compounding")
    pdf.body_text(
        "A SIP (Systematic Investment Plan) invests a fixed rupee amount regularly (e.g., monthly). "
        "Compounding means earning returns on both your original capital and prior profits: FV = P * (1 + r)^t. "
        "Example: Rs. 10,000 at 12% per year for 3 years grows to 10,000 * (1.12)^3 = Rs. 14,049.28."
    )

    pdf.subheading("1.5 Return, Risk, Risk-Free Rate & Diversification")
    pdf.bullet("Return", "How much an investment gains or loses over a time window.")
    pdf.bullet("Risk", "Uncertainty — how wildly actual returns swing around expectations, especially downward.")
    pdf.bullet("Risk-Free Rate (rf)", "Baseline return with near-zero default risk. This terminal uses India's 10Y G-Sec proxy: 6.5% p.a.")
    pdf.bullet("Diversification", "Holding imperfectly correlated assets so one company's bad news does not wipe out the whole portfolio.")
    pdf.bullet("OHLCV Data", "Every trading day records Open, High, Low, Close prices and Volume (shares traded).")

    pdf.callout("Small Example: Volatility Drag (Why Risk Matters)", [
        "Stock A gains +12% smoothly every year -> Rs. 100 becomes Rs. 125.44 after 2 years.",
        "Stock B gains +50% then drops -26% (same +12% arithmetic average) -> Rs. 100 * 1.50 * 0.74 = Rs. 111.00!"
    ], border_color=(217, 119, 6))

    # MODULE 1
    pdf.add_page()
    pdf.chapter_heading("Part II — Module 1", "Return Performance Analysis")
    pdf.body_text(
        "Module 1 tracks how fast an equity or index has grown across multiple horizons (1D, 1M=21d, 3M=63d, 6M=126d, 1Y=252d), "
        "compounded annual growth rate (CAGR), annualized mean log return, and excess return versus NIFTY 50 and its sector index. "
        "Log returns are time-additive, making econometric modeling (GARCH, VAR, rolling stats) clean."
    )
    pdf.add_formula_image([
        r"$R_t = \frac{P_t}{P_{t-1}} - 1 \quad (\mathrm{Simple}) \qquad\qquad r_t = \ln\!\left(\frac{P_t}{P_{t-1}}\right) \quad (\mathrm{Log\ Return})$",
        r"$\mathrm{CAGR} = \left(\frac{P_T}{P_0}\right)^{252/(N-1)} - 1 \qquad\qquad \mathrm{Excess} = R_{\mathrm{cum,stock}} - R_{\mathrm{cum,bench}}$"
    ], tmp_dir, "f_m1", height_mm=19)
    pdf.callout("Real NSE Banking Snapshot (sectors_config.json)", [
        f"FEDERALBNK.NS : 1Y = {fed['ret1y']*100:+.2f}%  |  2Y CAGR = {fed['cagr']*100:+.2f}%  |  Price = Rs. {fed['price']:.2f}",
        f"PNB.NS        : 3M = {pnb['ret3m']*100:+.2f}%  |  1Y = {pnb['ret1y']*100:+.2f}%  |  2Y CAGR = {pnb['cagr']*100:+.2f}%",
        f"ICICIBANK.NS  : 1Y = {icici['ret1y']*100:+.2f}%  |  2Y CAGR = {icici['cagr']*100:+.2f}%  |  Price = Rs. {icici['price']:.2f}",
        f"HDFCBANK.NS   : 3M = {hdfc['ret3m']*100:+.2f}%  |  1Y = {hdfc['ret1y']*100:+.2f}%  |  2Y CAGR = {hdfc['cagr']*100:+.2f}%",
    ], border_color=C_GREEN)

    # MODULE 2
    pdf.chapter_heading("Part II — Module 2", "Risk-Adjusted Performance Analysis")
    pdf.body_text(
        "Module 2 measures reward per unit of risk taken, comparing stocks fairly even when one is much more volatile than another."
    )
    pdf.add_formula_image([
        r"$\mathrm{Sharpe}=\frac{\mu_{\mathrm{ann}}-r_f}{\sigma_{\mathrm{ann}}} \qquad \mathrm{Sortino}=\frac{\mu_{\mathrm{ann}}-r_f}{\sigma_{\mathrm{down}}} \qquad \mathrm{Calmar}=\frac{\mathrm{CAGR}}{|\mathrm{MDD}|}$",
        r"$\mathrm{Treynor}=\frac{\mu_{\mathrm{ann}}-r_f}{\beta} \qquad \mathrm{IR}=\frac{\overline{r_i-r_m}\cdot 252}{\mathrm{std}(r_i-r_m)\sqrt{252}} \qquad \Omega=\frac{\sum\max(r_t-r_f/252,0)}{\sum\max(r_f/252-r_t,0)}$"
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
        "Downside risk focuses strictly on bad outcomes: worst-day cutoffs (VaR), average loss inside the worst 5% tail (CVaR), "
        "worst peak-to-trough fall (Max Drawdown), and sustained pain depth (Ulcer Index)."
    )
    pdf.add_formula_image([
        r"$\mathrm{VaR}_{95\%}^{\mathrm{param}} = -(\mu_d + z_{0.05}\sigma_d), \qquad \mathrm{CVaR}_{95\%} = -\mathbb{E}[\,r_t \mid r_t \leq -\mathrm{VaR}_{95\%}^{\mathrm{hist}}\,]$",
        r"$DD_t = \frac{W_t - \max_{s\leq t} W_s}{\max_{s\leq t} W_s}, \qquad \mathrm{Ulcer\ Index} = \sqrt{\frac{1}{T}\sum_{t=1}^{T} DD_t^2}$"
    ], tmp_dir, "f_m3", height_mm=19)
    pdf.callout("Small Example: VaR vs. CVaR on Rs. 1,00,000", [
        "1-day 95% VaR = 2.5% -> On 95 of 100 normal days, loss should stay under Rs. 2,500.",
        "95% CVaR = 3.5% -> On the worst 5% of days that breach VaR, the AVERAGE loss is Rs. 3,500."
    ])
    pdf.add_table(
        ["Ticker", "Param VaR 95%", "Hist VaR 99%", "CVaR 95%", "Max Drawdown", "Ulcer Index"],
        [
            ["ICICIBANK", f"{icici['var95']*100:.2f}%", f"{icici['histVar99']*100:.2f}%", f"{icici['cvar95']*100:.2f}%", f"{icici['maxDrawdown']*100:.2f}%", f"{icici['ulcerIndex']*100:.2f}%"],
            ["FEDERALBNK", f"{fed['var95']*100:.2f}%", f"{fed['histVar99']*100:.2f}%", f"{fed['cvar95']*100:.2f}%", f"{fed['maxDrawdown']*100:.2f}%", f"{fed['ulcerIndex']*100:.2f}%"],
            ["PNB", f"{pnb['var95']*100:.2f}%", f"{pnb['histVar99']*100:.2f}%", f"{pnb['cvar95']*100:.2f}%", f"{pnb['maxDrawdown']*100:.2f}%", f"{pnb['ulcerIndex']*100:.2f}%"],
            ["HDFCBANK", f"{hdfc['var95']*100:.2f}%", f"{hdfc['histVar99']*100:.2f}%", f"{hdfc['cvar95']*100:.2f}%", f"{hdfc['maxDrawdown']*100:.2f}%", f"{hdfc['ulcerIndex']*100:.2f}%"],
        ],
        [32, 30, 30, 28, 32, 28]
    )

    # MODULE 4
    pdf.add_page()
    pdf.chapter_heading("Part II — Module 4", "Volatility Analysis (Historical, Parkinson & GJR-GARCH)")
    pdf.body_text(
        "Volatility tends to cluster: calm weeks follow calm weeks and turbulent days follow turbulent days. "
        "Module 4 combines close-to-close volatility, intraday High-Low Parkinson volatility, and GJR-GARCH(1,1,1) "
        "to capture asymmetric leverage (bad news increasing volatility more than good news)."
    )
    pdf.add_formula_image([
        r"$\sigma_{\mathrm{Parkinson}}=\sqrt{\frac{252}{4\ln 2}\cdot\frac{1}{T}\sum_{t=1}^{T}\left[\ln\!\left(\frac{H_t}{L_t}\right)\right]^2}$",
        r"$\sigma_t^2 = \omega + (\alpha + \gamma \mathbb{I}_{\varepsilon_{t-1}<0})\varepsilon_{t-1}^2 + \beta\sigma_{t-1}^2, \qquad P=\alpha+\beta+\frac{\gamma}{2}, \qquad T_{1/2}=\frac{\ln(0.5)}{\ln(P)}$"
    ], tmp_dir, "f_m4", height_mm=20)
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
    pdf.chapter_heading("Part II — Module 5", "Market Sensitivity Analysis")
    pdf.body_text(
        "Measures how strongly a stock reacts when NIFTY 50 rises or falls. Ideal asymmetric winners capture more upside "
        "on bull days (>100%) and suffer less downside on bear days (<100%), producing a positive Capture Spread."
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
    pdf.chapter_heading("Part II — Module 6", "Stability & Consistency Analysis")
    pdf.body_text(
        "Evaluates whether returns are reliable or lottery-like. Tracks Daily/Monthly Win Rates, Rolling 63-Day Consistency "
        "(% of positive 3-month windows), Rolling Sharpe Std (lower = steadier), Skewness, Excess Kurtosis (fat tails), "
        "Hurst Exponent (H > 0.5 = trend persistence), and Gain-to-Pain ratio."
    )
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

    # MODULE 7 & 8
    pdf.add_page()
    pdf.chapter_heading("Part II — Module 7", "Liquidity & Trading Activity Analysis")
    pdf.body_text(
        "Liquidity measures how easily you can enter or exit a position without moving the price against yourself. "
        "High average daily turnover (Rs. Cr) and low Amihud illiquidity signal institutional-grade tradability."
    )
    pdf.add_formula_image([
        r"$\mathrm{Turnover\ (Cr)}=\frac{\mathrm{Close}\times\mathrm{Volume}}{10^7} \qquad \mathrm{RVOL}=\frac{\overline{V}_{5\mathrm{D}}}{\overline{V}_{63\mathrm{D}}} \qquad \mathrm{Amihud}=\mathrm{mean}\!\left(\frac{|r_t|}{\mathrm{Turnover}_t^{\mathrm{Cr}}}\right)\times 10^3$"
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

    pdf.chapter_heading("Part II — Module 8", "Systematic & Idiosyncratic Risk + FEVD Spillover")
    pdf.body_text(
        "Every stock's variance splits into Market (Systematic) risk — driven by NIFTY 50 — and Company-Specific (Idiosyncratic) "
        "risk — driven by earnings, management, and firm events. Module 8 combines CAPM R-squared decomposition with "
        "Diebold-Yilmaz (2012) Generalized FEVD to map shock contagion across stocks in the sector."
    )
    pdf.add_formula_image([
        r"$\sigma_i^2 = \beta_i^2 \sigma_m^2\ (\mathrm{Systematic}) + \sigma_{\varepsilon_i}^2\ (\mathrm{Idiosyncratic}) \qquad\qquad R^2 = \frac{\beta_i^2\sigma_m^2}{\sigma_i^2}$"
    ], tmp_dir, "f_m8", height_mm=14)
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

    # PART III: QSS
    pdf.chapter_heading("Part III — QSS", "8-Pillar Quantitative Security Scoring (0-100)")
    pdf.body_text(
        "To combine all 8 modules fairly on one scale, each pillar is standardized via cross-sectional Z-score inside its sector, "
        "weighted by importance, and mapped to a 0-100 score (50 = sector average). Interactive sliders in dashboard.html let "
        "you change weights and re-rank stocks live."
    )
    pdf.add_formula_image([
        r"$Z_k = \frac{F_k - \mu_k}{\sigma_k}, \qquad \mathrm{QSS}_Z = \frac{\sum_{k=1}^{8} w_k Z_k}{\sum_{k=1}^{8} w_k}, \qquad \mathrm{QSS}_{100} = \mathrm{clip}(50 + 18\cdot\mathrm{QSS}_Z,\; 5,\; 99)$"
    ], tmp_dir, "f_qss", height_mm=14)
    pdf.add_table(
        ["Pillar", "Default Wt", "Primary Inputs"],
        [
            ["1. Return Performance", "15%", "60% CAGR + 40% 3M Return"],
            ["2. Risk-Adjusted Performance", "20%", "50% Sharpe + 30% Sortino + 20% Calmar"],
            ["3. Downside Risk Protection", "15%", "Lower CVaR 95% & Lower |Max Drawdown|"],
            ["4. Volatility Resilience", "10%", "Lower GJR Persistence & Lower Hist Vol"],
            ["5. Market Sensitivity", "15%", "60% Jensen's Alpha + 40% Capture Spread"],
            ["6. Stability & Consistency", "10%", "Higher 63D Consistency & Lower Roll Sharpe Std"],
            ["7. Liquidity & Activity", "10%", "Higher ln(1+Turnover Cr) & Lower Amihud"],
            ["8. Idiosyncratic Independence", "5%", "Higher Idio % & Lower FEVD From-Others"],
        ],
        [58, 24, 98]
    )

    chart_path = make_banking_chart(sectors, tmp_dir)
    if pdf.get_y() + 80 > 276:
        pdf.add_page()
    pdf.image(chart_path, x=15, w=180)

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
