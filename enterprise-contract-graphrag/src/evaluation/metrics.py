from dataclasses import dataclass


@dataclass(frozen=True)
class RetrievalMetrics:
    recall_at_k: float
    reciprocal_rank: float


def retrieval_metrics(retrieved: list[str], relevant: set[str], k: int) -> RetrievalMetrics:
    top = retrieved[:k]
    recall = len(set(top) & relevant) / len(relevant) if relevant else 0.0
    rank = next((index for index, item in enumerate(top, start=1) if item in relevant), None)
    return RetrievalMetrics(recall, 1 / rank if rank else 0.0)
