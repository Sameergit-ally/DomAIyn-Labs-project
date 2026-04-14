import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export default function ScoreChart({ sentenceResults }) {
  const data = sentenceResults.map((result, index) => ({
    name: `S${index + 1}`,
    entailment: result.entailment_score,
    contradiction: result.contradiction_score,
    neutral: result.neutral_score,
    label: result.label,
  }));

  return (
    <div className="glass-card" style={{ padding: 16, minHeight: 360 }}>
      <ResponsiveContainer width="100%" height={340}>
        <BarChart data={data} layout="vertical">
          <CartesianGrid stroke="rgba(255,255,255,0.08)" strokeDasharray="3 3" />
          <XAxis type="number" domain={[0, 1]} tick={{ fill: "rgba(255,255,255,0.6)" }} />
          <YAxis dataKey="name" type="category" tick={{ fill: "rgba(255,255,255,0.6)" }} />
          <Tooltip
            contentStyle={{
              background: "rgba(7,7,26,0.85)",
              border: "1px solid rgba(255,255,255,0.1)",
              color: "rgba(255,255,255,0.92)",
            }}
          />
          <Legend />
          <Bar dataKey="entailment" fill="#00ff88" stackId="a" />
          <Bar dataKey="neutral" fill="#ffd60a" stackId="a" />
          <Bar dataKey="contradiction" fill="#ff3b30" stackId="a" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
