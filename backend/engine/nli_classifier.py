from __future__ import annotations

from typing import Any

import numpy as np
from nltk.tokenize import PunktSentenceTokenizer
from sentence_transformers import CrossEncoder


class NLIClassifier:
    def __init__(self) -> None:
        self.model_name = "cross-encoder/nli-deberta-v3-small"
        self.model = CrossEncoder(self.model_name)
        # For this model family the output order is:
        # [contradiction, entailment, neutral]
        self.label_map = {0: "contradiction", 1: "entailment", 2: "neutral"}
        self._sentence_tokenizer = PunktSentenceTokenizer()

    @staticmethod
    def _compute_severity_score(
        sentence_results: list[dict[str, Any]], total_sentences: int
    ) -> int:
        if total_sentences == 0:
            return 0

        weighted_contradiction = float(
            np.mean([item["contradiction_score"] for item in sentence_results])
        )
        hallucinated_ratio = float(
            sum(1 for item in sentence_results if item["label"] == "HALLUCINATED")
            / total_sentences
        )
        uncertain_ratio = float(
            sum(1 for item in sentence_results if item["label"] == "UNCERTAIN")
            / total_sentences
        )

        severity = (
            70.0 * weighted_contradiction
            + 20.0 * hallucinated_ratio
            + 10.0 * uncertain_ratio
        )
        return int(round(min(100.0, max(0.0, severity))))

    def analyze(self, source_text: str, response_text: str) -> dict[str, Any]:
        tokenized_sentences = list(self._sentence_tokenizer.span_tokenize(response_text))
        response_sentence_spans = []
        for start, end in tokenized_sentences:
            sentence = response_text[start:end].strip()
            if len(sentence) >= 10:
                response_sentence_spans.append((sentence, start, end))

        sentence_results: list[dict[str, Any]] = []
        confidences: list[float] = []

        for sentence, start, end in response_sentence_spans:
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
                    "start": start,
                    "end": end,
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
        severity_score = self._compute_severity_score(sentence_results, total)

        return {
            "verdict": verdict,
            "confidence": confidence,
            "severity_score": severity_score,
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
