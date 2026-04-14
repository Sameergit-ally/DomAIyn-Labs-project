import { useState } from "react";
import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8001";

export function useAnalyze() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  const analyze = async (sourceText, responseText) => {
    setLoading(true);
    setError(null);
    try {
      const response = await axios.post(`${API_BASE_URL}/api/analyze`, {
        source_text: sourceText,
        response_text: responseText,
      });
      setResult(response.data);
    } catch (err) {
      setError(err?.response?.data?.detail || "Failed to analyze text.");
    } finally {
      setLoading(false);
    }
  };

  return { loading, error, result, analyze };
}
