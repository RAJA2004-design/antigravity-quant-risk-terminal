import React, { useState, useMemo, useEffect } from "react";

const DEFAULT_QSS_WEIGHTS = {
  return: 15,
  risk_adjusted: 20,
  downside: 15,
  volatility: 10,
  sensitivity: 15,
  stability: 10,
  liquidity: 10,
  idiosyncratic: 5,
};

const MODULE_LIST = [
  { id: "m1", num: "1", title: "Return Performance" },
  { id: "m2", num: "2", title: "Risk-Adjusted" },
  { id: "m3", num: "3", title: "Downside Risk" },
  { id: "m4", num: "4", title: "Volatility" },
  { id: "m5", num: "5", title: "Market Sensitivity" },
  { id: "m6", num: "6", title: "Stability & Consistency" },
  { id: "m7", num: "7", title: "Liquidity & Activity" },
  { id: "m8", num: "8", title: "Systematic & Idiosyncratic" },
  { id: "all", num: "ALL", title: "All 8 Modules" },
];

export default function App() {
  const [sectorsConfig, setSectorsConfig] = useState({});
  const [selectedSector, setSelectedSector] = useState("Banking");
  const [workspace, setWorkspace] = useState("overview");
  const [activeModule, setActiveModule] = useState("m1");
  const [rfRate, setRfRate] = useState(0.065);
  const [selectedStock, setSelectedStock] = useState("");
  const [searchQuery, setSearchQuery] = useState("");
  const [qssWeights, setQssWeights] = useState(DEFAULT_QSS_WEIGHTS);
  const [lastUpdated, setLastUpdated] = useState("Loading 8-Module OHLCV Telemetry...");

  const hydrate = () => {
    Promise.all([
      fetch("sectors_config.json?t=" + Date.now()).then((r) => r.json()).catch(() => null),
      fetch("market_data.json?t=" + Date.now()).then((r) => r.json()).catch(() => null),
    ]).then(([secData, mktData]) => {
      if (secData && Object.keys(secData).length > 0) {
        setSectorsConfig(secData);
        if (!secData[selectedSector]) setSelectedSector(Object.keys(secData)[0]);
      }
      if (mktData?.metadata?.last_updated) setLastUpdated(mktData.metadata.last_updated);
    });
  };

  useEffect(() => {
    hydrate();
  }, []);

  const sec = sectorsConfig[selectedSector] || Object.values(sectorsConfig)[0];

  const qssRankings = useMemo(() => {
    if (!sec?.stocks?.length) return [];
    const zscore = (arr) => {
      const m = arr.reduce((a, b) => a + b, 0) / arr.length;
      const sd = Math.sqrt(arr.reduce((a, b) => a + (b - m) ** 2, 0) / Math.max(1, arr.length - 1));
      return !isFinite(sd) || sd < 1e-8 ? arr.map(() => 0) : arr.map((v) => (v - m) / sd);
    };
    const stocks = sec.stocks;
    const z1 = zscore(stocks.map((s) => 0.6 * (s.cagr ?? s.annRet ?? 0) + 0.4 * (s.ret3m ?? s.mom ?? 0)));
    const z2 = zscore(stocks.map((s) => {
      const sh = ((s.annRet ?? 0) - rfRate) / Math.max(0.01, s.annVol ?? 0.2);
      return 0.5 * sh + 0.3 * (s.sortino ?? sh * 1.3) + 0.2 * (s.calmar ?? 0.5);
    }));
    const z3 = zscore(stocks.map((s) => -0.6 * (s.cvar95 ?? 0.03) - 0.4 * Math.abs(s.maxDrawdown ?? -0.2)));
    const z4 = zscore(stocks.map((s) => -0.6 * (s.persistence ?? 0.9) - 0.4 * (s.annVol ?? 0.22)));
    const z5 = zscore(stocks.map((s) => 0.6 * (s.jensenAlpha ?? 0) + 0.4 * ((s.captureSpread ?? 0) / 100)));
    const z6 = zscore(stocks.map((s) => 0.6 * ((s.consistency63d ?? 55) / 100) - 0.4 * (s.rollingSharpeStd ?? 1.2)));
    const z7 = zscore(stocks.map((s) => 0.6 * Math.log1p(Math.max(0, s.avgTurnoverCr ?? 200)) - 0.4 * (s.amihud ?? 0.05)));
    const z8 = zscore(stocks.map((s) => 0.6 * ((s.idiosyncraticPct ?? 60) / 100) - 0.4 * ((s.fevdFrom ?? 50) / 100)));

    const totalW = Object.values(qssWeights).reduce((a, b) => a + b, 0) || 1;
    const scored = stocks.map((s, i) => {
      const qssZ =
        (qssWeights.return * z1[i] +
          qssWeights.risk_adjusted * z2[i] +
          qssWeights.downside * z3[i] +
          qssWeights.volatility * z4[i] +
          qssWeights.sensitivity * z5[i] +
          qssWeights.stability * z6[i] +
          qssWeights.liquidity * z7[i] +
          qssWeights.idiosyncratic * z8[i]) /
        totalW;
      return {
        ...s,
        dynSharpe: ((s.annRet ?? 0) - rfRate) / Math.max(0.01, s.annVol ?? 0.2),
        zReturn: z1[i], zRiskAdj: z2[i], zDownside: z3[i], zVol: z4[i],
        zSens: z5[i], zStab: z6[i], zLiq: z7[i], zIdio: z8[i],
        qssZ,
        score100: Math.max(5, Math.min(99, 50 + 18 * qssZ)),
      };
    });
    scored.sort((a, b) => b.score100 - a.score100);
    return scored.map((item, idx) => ({ ...item, rank: idx + 1 }));
  }, [sec, qssWeights, rfRate]);

  if (!sec) {
    return (
      <div style={{ background: "#070b12", color: "#94a3b8", minHeight: "100vh", padding: 48, textAlign: "center" }}>
        Loading Antigravity 8-Module Quantitative Risk Terminal...
      </div>
    );
  }

  const filteredStocks = searchQuery.trim()
    ? sec.stocks.filter((s) => s.ticker.toLowerCase().includes(searchQuery.toLowerCase()) || s.name.toLowerCase().includes(searchQuery.toLowerCase()))
    : sec.stocks;

  const currentStock = qssRankings.find((s) => s.ticker === selectedStock) || qssRankings[0] || sec.stocks[0];
  const totalW = Object.values(qssWeights).reduce((a, b) => a + b, 0) || 1;

  return (
    <div style={{ backgroundColor: "#070b12", color: "#e2e8f0", minHeight: "100vh", padding: "16px 24px", fontFamily: "system-ui, sans-serif" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", borderBottom: "1px solid #1e293b", paddingBottom: 14, marginBottom: 14, flexWrap: "wrap", gap: 10 }}>
        <div>
          <h1 style={{ margin: 0, fontSize: 19, fontWeight: 800 }}>ANTIGRAVITY QUANT RISK TERMINAL</h1>
          <div style={{ fontSize: 11, color: "#94a3b8" }}>8-Module Evaluation &amp; 8-Pillar QSS Engine | FEED: {lastUpdated}</div>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <button onClick={() => setWorkspace("overview")} style={{ background: workspace === "overview" ? "#00f2fe" : "#0f172a", color: workspace === "overview" ? "#070b12" : "#cbd5e1", border: "1px solid #1e293b", padding: "6px 12px", borderRadius: 6, fontWeight: 700 }}>
            Overview &amp; QSS Scorecard
          </button>
          <button onClick={() => setWorkspace("modules")} style={{ background: workspace === "modules" ? "#00f2fe" : "#0f172a", color: workspace === "modules" ? "#070b12" : "#cbd5e1", border: "1px solid #1e293b", padding: "6px 12px", borderRadius: 6, fontWeight: 700 }}>
            8-Module Evaluation Lab
          </button>
        </div>
      </div>

      <div style={{ display: "flex", gap: 10, marginBottom: 16, flexWrap: "wrap", alignItems: "center" }}>
        <select value={selectedSector} onChange={(e) => { setSelectedSector(e.target.value); setSelectedStock(""); }} style={{ background: "#0f172a", color: "#00f2fe", border: "1px solid #00f2fe", padding: "6px 10px", borderRadius: 6, fontWeight: 700 }}>
          {Object.keys(sectorsConfig).map((k) => (
            <option key={k} value={k}>{k.toUpperCase()} ({sectorsConfig[k].sectorIndex})</option>
          ))}
        </select>
        <input value={searchQuery} onChange={(e) => setSearchQuery(e.target.value)} placeholder="Search stock..." style={{ background: "#0f172a", color: "#e2e8f0", border: "1px solid #1e293b", padding: "6px 10px", borderRadius: 6 }} />
        <label style={{ fontSize: 12, color: "#94a3b8" }}>
          rf (%): <input type="number" step="0.5" value={(rfRate * 100).toFixed(1)} onChange={(e) => setRfRate((parseFloat(e.target.value) || 6.5) / 100)} style={{ width: 52, background: "#0f172a", color: "#00f2fe", border: "1px solid #1e293b", padding: 4 }} />
        </label>
        <span style={{ marginLeft: "auto", fontSize: 12, color: "#00f2fe", fontWeight: 700 }}>
          Active: {currentStock?.name} | QSS {currentStock?.score100?.toFixed(1)}/100
        </span>
      </div>

      {workspace === "overview" ? (
        <div style={{ background: "#0b121f", border: "1px solid #1e293b", borderRadius: 10, padding: 18 }}>
          <h2 style={{ marginTop: 0 }}>{sec.name} ({sec.sectorIndex}) &mdash; {sec.verdict}</h2>
          <p style={{ color: "#cbd5e1", fontSize: 13 }}>{sec.rationale}</p>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 10, marginBottom: 16 }}>
            {Object.keys(qssWeights).map((k) => (
              <div key={k} style={{ background: "#0f172a", padding: 8, borderRadius: 6, fontSize: 11 }}>
                <div>{k.toUpperCase()}: {Math.round((qssWeights[k] / totalW) * 100)}%</div>
                <input type="range" min="0" max="40" value={qssWeights[k]} onChange={(e) => setQssWeights({ ...qssWeights, [k]: Number(e.target.value) })} style={{ width: "100%" }} />
              </div>
            ))}
          </div>
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 12 }}>
            <thead>
              <tr style={{ borderBottom: "1px solid #334155", textAlign: "left", color: "#94a3b8" }}>
                <th style={{ padding: 6 }}>Rank</th><th style={{ padding: 6 }}>Ticker</th><th style={{ padding: 6 }}>QSS (0-100)</th>
                <th style={{ padding: 6 }}>CAGR</th><th style={{ padding: 6 }}>Sharpe</th><th style={{ padding: 6 }}>CVaR 95%</th>
                <th style={{ padding: 6 }}>Beta</th><th style={{ padding: 6 }}>63D Consist</th><th style={{ padding: 6 }}>Turnover Cr</th><th style={{ padding: 6 }}>Idio %</th>
              </tr>
            </thead>
            <tbody>
              {qssRankings.map((s) => (
                <tr key={s.ticker} onClick={() => setSelectedStock(s.ticker)} style={{ borderBottom: "1px solid #1e293b", cursor: "pointer" }}>
                  <td style={{ padding: 6, color: "#00f2fe", fontWeight: 700 }}>#{s.rank}</td>
                  <td style={{ padding: 6 }}>{s.ticker.replace(".NS", "")}</td>
                  <td style={{ padding: 6, fontWeight: 700 }}>{s.score100.toFixed(1)}</td>
                  <td style={{ padding: 6 }}>{((s.cagr ?? 0) * 100).toFixed(1)}%</td>
                  <td style={{ padding: 6 }}>{s.dynSharpe.toFixed(2)}</td>
                  <td style={{ padding: 6 }}>{((s.cvar95 ?? 0) * 100).toFixed(2)}%</td>
                  <td style={{ padding: 6 }}>{(s.betaNifty ?? 1).toFixed(2)}</td>
                  <td style={{ padding: 6 }}>{(s.consistency63d ?? 50).toFixed(1)}%</td>
                  <td style={{ padding: 6 }}>₹{(s.avgTurnoverCr ?? 0).toFixed(1)} Cr</td>
                  <td style={{ padding: 6 }}>{(s.idiosyncraticPct ?? 50).toFixed(1)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div style={{ background: "#0b121f", border: "1px solid #1e293b", borderRadius: 10, padding: 18 }}>
          <div style={{ display: "flex", gap: 6, flexWrap: "wrap", marginBottom: 14 }}>
            {MODULE_LIST.map((mod) => (
              <button key={mod.id} onClick={() => setActiveModule(mod.id)} style={{ background: activeModule === mod.id ? "#00f2fe" : "#0f172a", color: activeModule === mod.id ? "#070b12" : "#cbd5e1", border: "1px solid #1e293b", padding: "6px 10px", borderRadius: 6, fontSize: 11, fontWeight: 700 }}>
                {mod.num}. {mod.title}
              </button>
            ))}
          </div>
          <div style={{ fontSize: 12, color: "#cbd5e1" }}>
            Showing {filteredStocks.length} constituents in <strong>{selectedSector}</strong> (Active Module: {activeModule.toUpperCase()}). For full standalone zero-CDN SVG charts, open <code>dashboard.html</code> via <code>launch_dashboard.py</code>.
          </div>
        </div>
      )}
    </div>
  );
}
