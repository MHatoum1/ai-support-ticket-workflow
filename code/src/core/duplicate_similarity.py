import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Dict, Iterable


@dataclass
class IndexedDocument:
    ticket_id: str
    text: str
    vector: Counter[str]


class SemanticSimilarityIndex:
    """In-memory semantic-ish index using token cosine similarity."""

    _STOPWORDS = {
        "the",
        "a",
        "an",
        "and",
        "or",
        "to",
        "for",
        "of",
        "is",
        "are",
        "in",
        "on",
        "with",
        "my",
        "our",
        "your",
        "please",
        "help",
    }

    def __init__(self) -> None:
        self._documents: Dict[str, IndexedDocument] = {}

    def add(self, ticket_id: str, text: str) -> None:
        vector = self._vectorize(text)
        self._documents[ticket_id] = IndexedDocument(ticket_id=ticket_id, text=text, vector=vector)

    def has(self, ticket_id: str) -> bool:
        return ticket_id in self._documents

    def similarity(self, left: str, right: str) -> float:
        left_vec = self._vectorize(left)
        right_vec = self._vectorize(right)
        return round(self._cosine(left_vec, right_vec), 4)

    def query(self, text: str, top_k: int = 5, exclude_ticket_id: str | None = None) -> list[tuple[str, float]]:
        query_vec = self._vectorize(text)
        scored: list[tuple[str, float]] = []

        for ticket_id, doc in self._documents.items():
            if exclude_ticket_id and ticket_id == exclude_ticket_id:
                continue
            score = self._cosine(query_vec, doc.vector)
            if score > 0:
                scored.append((ticket_id, round(score, 4)))

        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def _vectorize(self, text: str) -> Counter[str]:
        tokens = [
            token
            for token in re.findall(r"[a-zA-Z0-9_]{2,}", text.lower())
            if token not in self._STOPWORDS
        ]
        return Counter(tokens)

    def _cosine(self, left: Counter[str], right: Counter[str]) -> float:
        if not left or not right:
            return 0.0

        intersection: Iterable[str] = set(left).intersection(right)
        dot = sum(left[t] * right[t] for t in intersection)
        norm_left = math.sqrt(sum(v * v for v in left.values()))
        norm_right = math.sqrt(sum(v * v for v in right.values()))

        if norm_left == 0 or norm_right == 0:
            return 0.0

        return dot / (norm_left * norm_right)
