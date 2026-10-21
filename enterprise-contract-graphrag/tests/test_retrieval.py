from src.evaluation.metrics import retrieval_metrics
from src.retrieval.demo import answer, retrieve
from src.retrieval.session_corpus import answer as answer_documents


def test_retrieval_metrics() -> None:
    metrics = retrieval_metrics(["a", "b", "c"], {"b", "d"}, 3)
    assert metrics.recall_at_k == 0.5
    assert metrics.reciprocal_rank == 0.5


def test_demo_rag_returns_traceable_evidence() -> None:
    evidence = retrieve("governing law", top_k=3)
    assert evidence
    assert all(item.chunk_id and item.document_id for item in evidence)
    result = answer("governing law", top_k=3)
    assert result.evidence
    assert "[contract_" in result.answer


def test_uploaded_document_rag_is_grounded() -> None:
    response, evidence = answer_documents(
        "What approval is required for assignment?",
        [("policy.md", "Assignment requires prior written approval from the legal director. Payment is due in 30 days.")],
    )
    assert "prior written approval" in response
    assert evidence and evidence[0].title == "policy.md"


def test_uploaded_document_rag_refuses_missing_evidence() -> None:
    response, evidence = answer_documents("What is the weather?", [("policy.md", "Assignment requires legal approval.")])
    assert response.startswith("Insufficient evidence")
    assert evidence == []
