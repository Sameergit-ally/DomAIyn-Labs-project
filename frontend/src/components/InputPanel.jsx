export default function InputPanel({
  sourceText,
  setSourceText,
  responseText,
  setResponseText,
}) {
  return (
    <div className="input-grid">
      <div>
        <div style={{ marginBottom: 8 }}>
          <div style={{ fontWeight: 700 }}>Source Passage</div>
          <div style={{ color: "var(--text-secondary)", fontSize: 13 }}>Ground truth document</div>
        </div>
        <div className="glass-card" style={{ padding: 20 }}>
          <textarea
            className="input-textarea"
            rows={12}
            value={sourceText}
            onChange={(e) => setSourceText(e.target.value)}
            placeholder="Paste the original source text here — the document the AI was supposed to use..."
          />
          <div style={{ textAlign: "right", marginTop: 8, color: "var(--text-secondary)", fontSize: 12 }}>
            {sourceText.length} chars
          </div>
        </div>
      </div>

      <div>
        <div style={{ marginBottom: 8 }}>
          <div style={{ fontWeight: 700 }}>AI Response</div>
          <div style={{ color: "var(--text-secondary)", fontSize: 13 }}>Text to verify</div>
        </div>
        <div className="glass-card" style={{ padding: 20 }}>
          <textarea
            className="input-textarea"
            rows={12}
            value={responseText}
            onChange={(e) => setResponseText(e.target.value)}
            placeholder="Paste the AI-generated response here — we'll check every claim against the source..."
          />
          <div style={{ textAlign: "right", marginTop: 8, color: "var(--text-secondary)", fontSize: 12 }}>
            {responseText.length} chars
          </div>
        </div>
      </div>
    </div>
  );
}
