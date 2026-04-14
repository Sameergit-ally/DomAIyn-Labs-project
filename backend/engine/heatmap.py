from __future__ import annotations

import nltk
from sklearn.metrics.pairwise import cosine_similarity

from engine.embedder import SentenceEmbedder


class HeatmapEngine:
    def generate_matrix(
        self, source_text: str, response_text: str, embedder: SentenceEmbedder
    ) -> dict:
        source_sentences = [s.strip() for s in nltk.sent_tokenize(source_text) if s.strip()]
        response_sentences = [s.strip() for s in nltk.sent_tokenize(response_text) if s.strip()]

        if not source_sentences or not response_sentences:
            return {
                "matrix": [],
                "source_sentences": source_sentences,
                "response_sentences": response_sentences,
            }

        source_vectors = embedder.embed(source_sentences)
        response_vectors = embedder.embed(response_sentences)
        similarity_matrix = cosine_similarity(response_vectors, source_vectors)

        return {
            "matrix": similarity_matrix.tolist(),
            "source_sentences": source_sentences,
            "response_sentences": response_sentences,
        }
