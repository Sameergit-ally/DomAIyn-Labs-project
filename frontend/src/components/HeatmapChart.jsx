import Plot from "react-plotly.js";

function truncateSentence(sentence) {
  return sentence.length > 35 ? `${sentence.slice(0, 35)}...` : sentence;
}

export default function HeatmapChart({ matrix, sourceSentences, responseSentences }) {
  return (
    <div
      style={{
        border: "1px solid var(--glass-border)",
        borderRadius: "var(--radius-md)",
        overflow: "hidden",
        padding: 16,
        background: "rgba(255,255,255,0.02)",
      }}
    >
      <Plot
        data={[
          {
            type: "heatmap",
            z: matrix,
            x: sourceSentences.map((s) => truncateSentence(s)),
            y: responseSentences.map((s) => truncateSentence(s)),
            colorscale: [
              [0, "#ff3b30"],
              [0.5, "#ffd60a"],
              [1, "#00ff88"],
            ],
            hovertemplate: "Source: %{x}<br>Response: %{y}<br>Similarity: %{z:.3f}<extra></extra>",
          },
        ]}
        layout={{
          autosize: true,
          paper_bgcolor: "rgba(0,0,0,0)",
          plot_bgcolor: "rgba(7,7,26,0.6)",
          font: { color: "rgba(255,255,255,0.7)", family: "Space Grotesk" },
          margin: { l: 180, r: 20, t: 20, b: 180 },
          xaxis: { tickangle: -45, color: "rgba(255,255,255,0.5)" },
          yaxis: { color: "rgba(255,255,255,0.5)" },
        }}
        config={{ responsive: true, displayModeBar: false }}
        style={{ width: "100%" }}
      />
    </div>
  );
}
