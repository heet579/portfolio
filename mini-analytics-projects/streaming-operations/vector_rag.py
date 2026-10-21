"""Dependency-light vector retrieval over aggregated streaming evidence."""

import hashlib
import re

import numpy as np
import pandas as pd

DIMENSIONS = 384


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9_]+", text.lower())


def embed(text: str) -> np.ndarray:
    vector = np.zeros(DIMENSIONS, dtype=float)
    tokens = _tokens(text)
    for token in tokens:
        digest = hashlib.sha256(token.encode()).digest()
        index = int.from_bytes(digest[:4], "big") % DIMENSIONS
        vector[index] += 1.0 + min(len(token), 12) / 12
    norm = np.linalg.norm(vector)
    return vector / norm if norm else vector


def build_evidence(events: pd.DataFrame) -> list[dict]:
    frame = events.copy()
    frame["event_time"] = pd.to_datetime(frame.event_time, utc=True)
    frame["window"] = frame.event_time.dt.floor("30min")
    grouped = frame.groupby(["window", "source"], as_index=False).agg(
        events=("event_id", "count"),
        p95_ms=("processing_ms", lambda values: values.quantile(.95)),
        failure_rate=("event_type", lambda values: (values == "failed").mean() * 100),
        invalid_rate=("payload_valid", lambda values: (~values).mean() * 100),
    )
    evidence = []
    for row in grouped.itertuples(index=False):
        status = "incident" if row.invalid_rate > 5 or row.p95_ms > 350 else "normal"
        text = (
            f"{row.source} at {row.window}: {row.events} events, p95 processing latency {row.p95_ms:.1f} ms, "
            f"failure rate {row.failure_rate:.2f}%, invalid payload rate {row.invalid_rate:.2f}%, status {status}."
        )
        evidence.append({"id": f"{row.source}:{row.window.isoformat()}", "source": row.source, "timestamp": row.window, "text": text, "vector": embed(text)})
    return evidence


def ask(question: str, evidence: list[dict], limit: int = 4) -> dict:
    query_vector = embed(question)
    ranked = sorted(evidence, key=lambda item: float(np.dot(query_vector, item["vector"])), reverse=True)[:limit]
    useful = [item for item in ranked if float(np.dot(query_vector, item["vector"])) > 0.08]
    if not useful:
        return {"answer": "Insufficient indexed event evidence for that question.", "evidence": [], "confidence": 0}
    incident_rows = [item for item in useful if "status incident" in item["text"]]
    if incident_rows:
        lead = incident_rows[0]
        answer = f"The strongest retrieved signal is an incident in {lead['source']}. {lead['text']}"
    else:
        lead = useful[0]
        answer = f"The strongest matching operational window appears normal. {lead['text']}"
    scores = [float(np.dot(query_vector, item["vector"])) for item in useful]
    return {"answer": answer, "evidence": useful, "confidence": min(99, round(max(scores) * 160))}

