from __future__ import annotations

from typing import Any

import nltk
import numpy as np
from sentence_transformers import CrossEncoder


class NLIClassifier:
    def __init__(self) -> None:
        self.model = CrossEncoder("cross-encoder/nli-deberta-v3-small")
        # For this model family the output order is:
        # [contradiction, entailment, neutral]
        self.label_map = {0: "contradiction", 1: "entailment", 2: "neutral"}

    def analyze(self, source_text: str, response_text: str) -> dict[str, Any]:
        response_sentences = [
            sentence.strip()
            for sentence in nltk.sent_tokenize(response_text)
            if len(sentence.strip()) >= 10
        ]

        sentence_results: list[dict[str, Any]] = []
        confidences: list[float] = []

        for sentence in response_sentences:
            scores = self.model.predict([(source_text, sentence)], apply_softmax=True)[0]
            contradiction_score = float(scores[0])
            entailment_score = float(scores[1])
            neutral_score = float(scores[2])

            max_index = int(np.argmax(scores))
            raw_label = self.label_map[max_index]
            if raw_label == "entailment":
                label = "FAITHFUL"
            elif raw_label == "contradiction":
                label = "HALLUCINATED"
            else:
                label = "UNCERTAIN"

            confidences.append(float(np.max(scores)))
            sentence_results.append(
                {
                    "sentence": sentence,
                    "label": label,
                    "entailment_score": entailment_score,
                    "contradiction_score": contradiction_score,
                    "neutral_score": neutral_score,
                }
            )

        total = len(sentence_results)
        faithful_count = sum(1 for item in sentence_results if item["label"] == "FAITHFUL")
        hallucinated_count = sum(
            1 for item in sentence_results if item["label"] == "HALLUCINATED"
        )
        uncertain_count = sum(1 for item in sentence_results if item["label"] == "UNCERTAIN")

        faithful_pct = faithful_count / total if total else 0.0
        hallucinated_pct = hallucinated_count / total if total else 0.0
        uncertain_pct = uncertain_count / total if total else 0.0

        if hallucinated_pct > 0.3:
            verdict = "HALLUCINATED"
        elif uncertain_pct > 0.5:
            verdict = "UNCERTAIN"
        else:
            verdict = "FAITHFUL"

        confidence = float(np.mean(confidences)) if confidences else 0.0

        return {
            "verdict": verdict,
            "confidence": confidence,
            "sentence_results": sentence_results,
            "stats": {
                "total": total,
                "faithful_count": faithful_count,
                "hallucinated_count": hallucinated_count,
                "uncertain_count": uncertain_count,
                "faithful_pct": faithful_pct,
                "hallucinated_pct": hallucinated_pct,
                "uncertain_pct": uncertain_pct,
            },
        }
