const COLORS = {
  FAITHFUL: "var(--color-faithful)",
  HALLUCINATED: "var(--color-hallucinated)",
  UNCERTAIN: "var(--color-uncertain)",
};

const ICONS = {
  FAITHFUL: "✓",
  HALLUCINATED: "✗",
  UNCERTAIN: "?",
};

export default function VerdictCard({ verdict, confidence, stats }) {
  const color = COLORS[verdict] || "var(--text-primary)";
  const width = `${Math.max(0, Math.min(100, confidence * 100))}%`;

  return (
    <div
      className={`glass-card verdict-${verdict.toLowerCase()}`}
      style={{ padding: 28, textAlign: "center", marginBottom: 18 }}
    >
      <div style={{ fontSize: 72, color }}>{ICONS[verdict]}</div>
      <div style={{ fontSize: 36, fontWeight: 800, color }}>{verdict}</div>
      <div style={{ color: "var(--text-secondary)", marginTop: 6 }}>
        Confidence: {(confidence * 100).toFixed(1)}%
      </div>
      <div className="score-bar-track" style={{ margin: "14px auto", maxWidth: 500, height: 8 }}>
        <div className="score-bar-fill" style={{ width, background: color }} />
      </div>
      <div style={{ display: "flex", gap: 10, justifyContent: "center", flexWrap: "wrap" }}>
        <span className="stat-pill faithful">{stats.faithful_count} Faithful</span>
        <span className="stat-pill hallucinated">{stats.hallucinated_count} Hallucinated</span>
        <span className="stat-pill uncertain">{stats.uncertain_count} Uncertain</span>
      </div>
    </div>
  );
}
