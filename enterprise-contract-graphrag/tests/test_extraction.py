import pytest
from pydantic import ValidationError

from src.extraction.cache import cache_key
from src.extraction.resolution import normalized_name, resolve
from src.extraction.schemas import ExtractionResponse
from src.extraction.validation import evidence_matches, validate_response


def valid_response() -> dict[str, object]:
    return {
        "entities": [
            {
                "temporary_id": "e1",
                "entity_type": "Party",
                "canonical_name": "Acme Corporation",
                "aliases": ["Acme", "ACME", "Acme Corporation"],
                "description": "Named party",
                "source_chunk_id": "chunk_1",
                "evidence_text": "Acme Corporation",
                "confidence": 0.98,
            },
            {
                "temporary_id": "e2",
                "entity_type": "Agreement",
                "canonical_name": "License Agreement",
                "aliases": [],
                "description": "Agreement",
                "source_chunk_id": "chunk_1",
                "evidence_text": "License Agreement",
                "confidence": 0.96,
            },
        ],
        "relationships": [
            {
                "source_temporary_id": "e1",
                "relationship_type": "PARTY_TO",
                "target_temporary_id": "e2",
                "source_chunk_id": "chunk_1",
                "evidence_text": "Acme Corporation enters this License Agreement",
                "confidence": 0.95,
            }
        ],
    }


def test_schema_alias_and_ontology_validation() -> None:
    response = ExtractionResponse.model_validate(valid_response())
    assert response.entities[0].aliases == ["Acme"]
    invalid = valid_response()
    invalid["entities"][0]["entity_type"] = "Company"  # type: ignore[index]
    with pytest.raises(ValidationError):
        ExtractionResponse.model_validate(invalid)


def test_evidence_and_relationship_validation() -> None:
    text = "Acme Corporation enters this License Agreement."
    response = ExtractionResponse.model_validate(valid_response())
    assert validate_response(response, "chunk_1", text) == response
    assert evidence_matches("Acme Corporation", text)


def test_cache_and_resolution() -> None:
    assert cache_key("text", "model") == cache_key("text", "model")
    assert cache_key("text", "model") != cache_key("text", "other")
    assert normalized_name("ACME Corp.") == "acme corporation"
    match = resolve("ACME Corp.", [], {"acme corporation": ("Acme Corporation", ["Acme"])})
    assert match and match.canonical_name == "Acme Corporation"
