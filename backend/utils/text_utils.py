from __future__ import annotations

import nltk


def clean_text(text: str) -> str:
    return " ".join(text.strip().split())


def split_sentences(text: str, min_chars: int = 1) -> list[str]:
    return [
        sentence.strip()
        for sentence in nltk.sent_tokenize(clean_text(text))
        if len(sentence.strip()) >= min_chars
    ]
