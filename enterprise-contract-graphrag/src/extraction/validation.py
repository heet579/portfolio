import re
from difflib import SequenceMatcher

from src.extraction.ontology import EntityType, RelationshipType
from src.extraction.schemas import ExtractionResponse

COMPATIBILITY: dict[RelationshipType, set[tuple[EntityType, EntityType]]] = {
    RelationshipType.PARTY_TO: {(EntityType.PARTY, EntityType.AGREEMENT)},
    RelationshipType.CONTAINS_CLAUSE: {(EntityType.AGREEMENT, EntityType.CLAUSE)},
    RelationshipType.GOVERNED_BY: {(EntityType.AGREEMENT, EntityType.JURISDICTION)},
    RelationshipType.EFFECTIVE_ON: {(EntityType.AGREEMENT, EntityType.DATE)},
    RelationshipType.EXPIRES_ON: {(EntityType.AGREEMENT, EntityType.DATE)},
    RelationshipType.REQUIRES: {(EntityType.CLAUSE, EntityType.OBLIGATION)},
    RelationshipType.RESTRICTS: {(EntityType.CLAUSE, EntityType.PARTY)},
    RelationshipType.APPLIES_TO: {(EntityType.CLAUSE, EntityType.PRODUCT_OR_ASSET)},
    RelationshipType.SUPPORTED_BY: {
        (kind, EntityType.SOURCE_CHUNK) for kind in EntityType if kind != EntityType.SOURCE_CHUNK
    },
    RelationshipType.REFERENCES: {(EntityType.AGREEMENT, EntityType.AGREEMENT)},
}


def normalize(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip().casefold()


def evidence_matches(evidence: str, text: str) -> bool:
    evidence_value, text_value = normalize(evidence), normalize(text)
    if not evidence_value:
        return False
    if evidence_value in text_value:
        return True
    return SequenceMatcher(None, evidence_value, text_value).quick_ratio() >= 0.92


def validate_response(response: ExtractionResponse, chunk_id: str, text: str) -> ExtractionResponse:
    by_id = {entity.temporary_id: entity for entity in response.entities}
    if len(by_id) != len(response.entities):
        raise ValueError("temporary IDs must be unique")
    for entity in response.entities:
        if entity.source_chunk_id != chunk_id:
            raise ValueError("entity chunk ID mismatch")
        if not evidence_matches(entity.evidence_text, text):
            raise ValueError("entity evidence is not traceable")
    for relationship in response.relationships:
        source = by_id.get(relationship.source_temporary_id)
        target = by_id.get(relationship.target_temporary_id)
        if source is None or target is None:
            raise ValueError("relationship endpoint missing")
        if source.temporary_id == target.temporary_id:
            raise ValueError("self relationships are rejected")
        if relationship.source_chunk_id != chunk_id:
            raise ValueError("relationship chunk ID mismatch")
        if (source.entity_type, target.entity_type) not in COMPATIBILITY[
            relationship.relationship_type
        ]:
            raise ValueError("incompatible relationship")
        if not evidence_matches(relationship.evidence_text, text):
            raise ValueError("relationship evidence is not traceable")
    return response
