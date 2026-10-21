import json
import re
from functools import lru_cache
from pathlib import Path

from src.ingestion.chunker import chunk_contract
from src.retrieval.models import Answer, Evidence

STOPWORDS = {
    "the",
    "a",
    "an",
    "and",
    "or",
    "of",
    "to",
    "in",
    "is",
    "are",
    "what",
    "who",
    "which",
    "this",
    "that",
}


def terms(value: str) -> set[str]:
    return {
        word
        for word in re.findall(r"[a-z0-9]+", value.casefold())
        if len(word) > 2 and word not in STOPWORDS
    }


@lru_cache(maxsize=1)
def demo_corpus(limit: int = 30) -> tuple[Evidence, ...]:
    output: list[Evidence] = []
    with Path("data/clean/contracts.jsonl").open(encoding="utf-8") as source:
        for index, line in enumerate(source):
            if index >= limit:
                break
            record = json.loads(line)
            for chunk in chunk_contract(record["text"]):
                output.append(
                    Evidence(
                        chunk_id=chunk.chunk_id,
                        document_id=record["document_id"],
                        title=record["title"],
                        section_path=list(chunk.section_path),
                        text=chunk.text,
                        score=0,
                        source="demo_lexical",
                    )
                )
    return tuple(output)


def retrieve(question: str, top_k: int = 6) -> list[Evidence]:
    query = terms(question)
    scored: list[Evidence] = []
    for evidence in demo_corpus():
        words = terms(evidence.text)
        score = len(query & words) / max(1, len(query))
        if score:
            scored.append(evidence.model_copy(update={"score": score}))
    return sorted(scored, key=lambda item: item.score, reverse=True)[:top_k]


def answer(question: str, top_k: int = 6) -> Answer:
    evidence = retrieve(question, top_k)
    if not evidence:
        response = "I do not have enough evidence in the demo corpus to answer that question."
    else:
        query_terms = terms(question)
        sentences: list[tuple[float, str, str]] = []
        for item in evidence:
            for sentence in re.split(r"(?<=[.!?])\s+", item.text):
                score = len(query_terms & terms(sentence)) / max(1, len(query_terms))
                if score:
                    sentences.append((score, sentence.strip(), item.chunk_id))
        selected = sorted(sentences, reverse=True)[:3]
        response = " ".join(f"{sentence} [{chunk_id}]" for _, sentence, chunk_id in selected)
    return Answer(
        question=question, answer=response, evidence=evidence, mode="demo lexical retrieval"
    )
