from __future__ import annotations

from collections import Counter
import re
from typing import Any


def _token_set(text: str) -> set[str]:
    return {
        token.lower()
        for token in re.findall(r"[A-Za-z0-9]+", text)
        if len(token.strip()) >= 2
    }


def _token_spans(text: str) -> list[tuple[str, int, int]]:
    spans: list[tuple[str, int, int]] = []
    for match in re.finditer(r"[A-Za-z0-9]+", text):
        token = match.group(0)
        if len(token.strip()) >= 2:
            spans.append((token.lower(), match.start(), match.end()))
    return spans


class AttributionEngine:
    """Produces response-text spans that most influenced the NLI result."""

    def generate_spans(
        self, source_text: str, response_text: str, sentence_results: list[dict[str, Any]]
    ) -> dict[str, Any]:
        source_tokens = _token_set(source_text)
        source_token_counts = Counter(
            token.lower() for token in re.findall(r"[A-Za-z0-9]+", source_text)
        )
        spans: list[dict[str, Any]] = []
        token_attributions: list[dict[str, Any]] = []

        for item in sentence_results:
            sentence = item.get("sentence", "")
            start = int(item.get("start", 0))
            end = int(item.get("end", start))
            contradiction_score = float(item.get("contradiction_score", 0.0))
            label = item.get("label", "UNCERTAIN")

            sentence_tokens = _token_set(sentence)
            overlap_ratio = (
                len(sentence_tokens & source_tokens) / max(1, len(sentence_tokens))
            )
            contribution = max(0.0, contradiction_score * (1.0 - overlap_ratio))

            spans.append(
                {
                    "start": start,
                    "end": end,
                    "text": response_text[start:end],
                    "label": label,
                    "contribution_score": round(contribution, 4),
                    "overlap_ratio": round(overlap_ratio, 4),
                }
            )

            local_token_spans = _token_spans(sentence)
            sentence_strength = max(0.0, contradiction_score * (1.0 - overlap_ratio))
            for token, token_start, token_end in local_token_spans:
                rarity_factor = 1.0 / max(1.0, float(source_token_counts.get(token, 0)))
                novelty_factor = 1.0 if token not in source_tokens else 0.35
                token_score = min(1.0, sentence_strength * novelty_factor * rarity_factor)
                token_attributions.append(
                    {
                        "start": start + token_start,
                        "end": start + token_end,
                        "text": response_text[start + token_start : start + token_end],
                        "token": token,
                        "score": round(token_score, 4),
                    }
                )

        ranked_spans = sorted(
            spans, key=lambda span: span["contribution_score"], reverse=True
        )
        ranked_tokens = sorted(
            token_attributions, key=lambda token: token["score"], reverse=True
        )
        return {
            "attribution": {
                "response_spans": ranked_spans,
                "token_spans": ranked_tokens[:200],
            }
        }
