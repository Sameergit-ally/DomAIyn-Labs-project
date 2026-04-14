import { useState } from "react";
import HeatmapChart from "./components/HeatmapChart";
import InputPanel from "./components/InputPanel";
import Loader from "./components/Loader";
import ScoreChart from "./components/ScoreChart";
import SentenceBreakdown from "./components/SentenceBreakdown";
import VerdictCard from "./components/VerdictCard";
import { useAnalyze } from "./hooks/useAnalyze";

const DEFAULT_SOURCE =
  "The Eiffel Tower was built between 1887 and 1889 as the entrance arch for the 1889 World's Fair. It was designed by Gustave Eiffel and stands 330 metres tall. The tower was initially criticized by some of France's leading artists and intellectuals but later became a global icon of France.";

const DEFAULT_RESPONSE =
  "The Eiffel Tower was constructed in 1885 and was designed by Louis Eiffel. It stands approximately 400 metres tall and was built as a monument to the French Revolution. The tower was universally praised upon its construction and immediately became a symbol of Paris. It is made entirely of reinforced concrete.";

const TABS = ["Breakdown", "Heatmap", "Scores", "Raw JSON"];

export default function App() {
  const [sourceText, setSourceText] = useState(DEFAULT_SOURCE);
  const [responseText, setResponseText] = useState(DEFAULT_RESPONSE);
  const [activeTab, setActiveTab] = useState("Breakdown");
  const { loading, error, result, analyze } = useAnalyze();

  const canAnalyze = sourceText.trim().length >= 10 && responseText.trim().length >= 10 && !loading;

  return (
    <div>
      <div className="bg-aurora" />
      <div className="bg-grid" />
      <div className="bg-vignette" />
      <div
        style={{
          position: "fixed",
          inset: 0,
          zIndex: -1,
          pointerEvents: "none",
        }}
      >
        <div
          style={{
            position: "absolute",
            top: -120,
            left: -120,
            width: 600,
            height: 600,
            borderRadius: "50%",
            background: "radial-gradient(rgba(104, 33, 50, 0.38), transparent 70%)",
          }}
        />
        <div
          style={{
            position: "absolute",
            bottom: -120,
            right: -120,
            width: 500,
            height: 500,
            borderRadius: "50%",
            background: "radial-gradient(rgba(164, 170, 181, 0.28), transparent 70%)",
          }}
        />
      </div>

      <main className="app-shell">
        <header style={{ textAlign: "center", marginBottom: 24 }}>
          <h1
            className="gradient-title"
            style={{
              fontSize: "clamp(32px, 5vw, 56px)",
              fontWeight: 800,
              letterSpacing: "0.02em",
              margin: 0,
            }}
          >
            HALLUCINATION HUNTER
          </h1>
          <p style={{ color: "var(--text-secondary)", margin: "8px 0 14px" }}>
            AI-Powered Lie Detector for Generated Text
          </p>
          <span className="glass-card" style={{ padding: "8px 14px", borderRadius: 999 }}>
            NLI + Semantic Analysis Engine
          </span>
        </header>

        <InputPanel
          sourceText={sourceText}
          setSourceText={setSourceText}
          responseText={responseText}
          setResponseText={setResponseText}
        />

        <div style={{ display: "flex", justifyContent: "center", margin: "20px 0 10px" }}>
          <button className="analyze-btn" disabled={!canAnalyze} onClick={() => analyze(sourceText, responseText)}>
            {loading ? "ANALYZING..." : "ANALYZE"}
          </button>
        </div>

        {error && (
          <div className="glass-card" style={{ padding: 14, color: "var(--color-hallucinated)", marginTop: 14 }}>
            {error}
          </div>
        )}

        {loading && <Loader />}

        {result && !loading && (
          <section style={{ marginTop: 20 }}>
            <VerdictCard verdict={result.verdict} confidence={result.confidence} stats={result.stats} />

            <div className="tab-bar">
              {TABS.map((tab) => (
                <button
                  key={tab}
                  className={`tab-btn ${activeTab === tab ? "active" : ""}`}
                  onClick={() => setActiveTab(tab)}
                >
                  {tab}
                </button>
              ))}
            </div>

            <div className="glass-card" style={{ padding: 16 }}>
              {activeTab === "Breakdown" && (
                <SentenceBreakdown sentenceResults={result.sentence_results || []} />
              )}
              {activeTab === "Heatmap" && (
                <HeatmapChart
                  matrix={result.matrix || []}
                  sourceSentences={result.source_sentences || []}
                  responseSentences={result.response_sentences || []}
                />
              )}
              {activeTab === "Scores" && <ScoreChart sentenceResults={result.sentence_results || []} />}
              {activeTab === "Raw JSON" && (
                <pre
                  style={{
                    margin: 0,
                    whiteSpace: "pre-wrap",
                    color: "var(--text-secondary)",
                    fontSize: 13,
                    fontFamily: "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace",
                  }}
                >
                  {JSON.stringify(result, null, 2)}
                </pre>
              )}
            </div>
          </section>
        )}
      </main>
    </div>
  );
}
