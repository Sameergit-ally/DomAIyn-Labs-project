const SCORE_COLORS = {
  entailment: "#00ff88",
  neutral: "#ffd60a",
  contradiction: "#ff3b30",
};

function LabelClass(label) {
  if (label === "FAITHFUL") return "faithful";
  if (label === "HALLUCINATED") return "hallucinated";
  return "uncertain";
}

function ScoreBar({ name, value, color }) {
  return (
    <div style={{ flex: 1, minWidth: 120 }}>
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          marginBottom: 6,
          fontSize: 12,
          color: "var(--text-secondary)",
        }}
      >
        <span>{name}</span>
        <span>{(value * 100).toFixed(1)}%</span>
      </div>
      <div className="score-bar-track">
        <div className="score-bar-fill" style={{ width: `${value * 100}%`, background: color }} />
      </div>
    </div>
  );
}

export default function SentenceBreakdown({ sentenceResults }) {
  return (
    <div>
      {sentenceResults.map((result, idx) => (
        <div key={`${idx}-${result.label}`} className={`sentence-card ${LabelClass(result.label)}`}>
          <div style={{ fontSize: 14, lineHeight: 1.6, marginBottom: 12 }}>{result.sentence}</div>
          <div style={{ display: "flex", gap: 12, alignItems: "center", flexWrap: "wrap" }}>
            <span className={`stat-pill ${LabelClass(result.label)}`}>{result.label}</span>
            <div style={{ display: "flex", gap: 10, flex: 1 }}>
              <ScoreBar
                name="Entailment"
                value={result.entailment_score}
                color={SCORE_COLORS.entailment}
              />
              <ScoreBar name="Neutral" value={result.neutral_score} color={SCORE_COLORS.neutral} />
              <ScoreBar
                name="Contradiction"
                value={result.contradiction_score}
                color={SCORE_COLORS.contradiction}
              />
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
