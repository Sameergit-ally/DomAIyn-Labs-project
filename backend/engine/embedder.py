from __future__ import annotations

from sentence_transformers import SentenceTransformer
import numpy as np


class SentenceEmbedder:
    def __init__(self) -> None:
        self.model = SentenceTransformer("all-MiniLM-L6-v2")

    def embed(self, sentences: list[str]) -> np.ndarray:
        return self.model.encode(sentences, convert_to_numpy=True)
