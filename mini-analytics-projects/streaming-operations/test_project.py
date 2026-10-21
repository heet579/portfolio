from generate_data import generate, validate
from vector_rag import ask, build_evidence


def test_stream_is_valid_and_deterministic():
    events = generate(); validate(events)
    assert events.event_id.is_unique
    assert events.equals(generate())


def test_documented_incident_is_detectable():
    events = generate()
    incident = events[(events.event_time >= "2026-07-04T09:00:00Z") & (events.event_time < "2026-07-04T10:20:00Z") & (events.source == "payment_gateway")]
    assert (~incident.payload_valid).mean() > 0.10
    assert incident.processing_ms.quantile(.95) > 300


def test_vector_rag_returns_cited_incident_evidence():
    evidence = build_evidence(generate())
    result = ask("invalid payment gateway payload incident", evidence)
    assert result["evidence"]
    assert any(item["source"] == "payment_gateway" for item in result["evidence"])
