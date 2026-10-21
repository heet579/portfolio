"""In-memory retrieval for user-supplied enterprise documents."""

from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass

from src.ingestion.chunker import chunk_contract


@dataclass(frozen=True)
class SessionEvidence:
    chunk_id: str
    title: str
    text: str
    score: float


def _terms(text: str) -> list[str]:
    return re.findall(r"[a-z0-9_$%.-]+", text.casefold())


def _vector(text: str, dimensions: int = 512) -> dict[int, float]:
    counts: dict[int, float] = {}
    for token in _terms(text):
        index = int.from_bytes(hashlib.sha256(token.encode()).digest()[:4], "big") % dimensions
        counts[index] = counts.get(index, 0.0) + 1.0
    norm = math.sqrt(sum(value * value for value in counts.values())) or 1.0
    return {index: value / norm for index, value in counts.items()}


def _similarity(left: dict[int, float], right: dict[int, float]) -> float:
    return sum(value * right.get(index, 0.0) for index, value in left.items())


def retrieve(question: str, documents: list[tuple[str, str]], top_k: int = 5) -> list[SessionEvidence]:
    query = _vector(question)
    candidates: list[SessionEvidence] = []
    for title, text in documents:
        for chunk in chunk_contract(text, target_tokens=550, overlap_tokens=70):
            score = _similarity(query, _vector(chunk.text))
            if score > 0.03:
                candidates.append(SessionEvidence(chunk.chunk_id, title, chunk.text, score))
    return sorted(candidates, key=lambda item: item.score, reverse=True)[:top_k]


def answer(question: str, documents: list[tuple[str, str]], top_k: int = 5) -> tuple[str, list[SessionEvidence]]:
    evidence = retrieve(question, documents, top_k)
    if not evidence:
        return "Insufficient evidence in the uploaded enterprise documents.", []
    question_terms = set(_terms(question))
    sentences: list[tuple[int, str]] = []
    for item in evidence:
        for sentence in re.split(r"(?<=[.!?])\s+", item.text):
            overlap = len(question_terms & set(_terms(sentence)))
            if overlap:
                sentences.append((overlap, sentence.strip()))
    selected = [sentence for _, sentence in sorted(sentences, reverse=True)[:3] if sentence]
    response = " ".join(selected) if selected else "Relevant evidence was retrieved; inspect the cited passages below."
    return response, evidence
