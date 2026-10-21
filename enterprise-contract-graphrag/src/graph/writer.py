import datetime as dt
import hashlib

from neo4j import Driver

from src.extraction.prompt import PROMPT_VERSION
from src.extraction.resolution import canonical_id, normalized_name
from src.extraction.schemas import ExtractionResponse

CONSTRAINTS = [
    "CREATE CONSTRAINT entity_id IF NOT EXISTS FOR (n:Entity) REQUIRE n.id IS UNIQUE",
    "CREATE CONSTRAINT chunk_id IF NOT EXISTS FOR (n:SourceChunk) REQUIRE n.chunk_id IS UNIQUE",
    "CREATE INDEX entity_type IF NOT EXISTS FOR (n:Entity) ON (n.entity_type)",
    "CREATE INDEX normalized_name IF NOT EXISTS FOR (n:Entity) ON (n.normalized_name)",
]


def ensure_schema(driver: Driver) -> None:
    with driver.session() as session:
        for statement in CONSTRAINTS:
            session.run(statement).consume()


def write(
    driver: Driver, document_id: str, chunk_id: str, model: str, response: ExtractionResponse
) -> None:
    ensure_schema(driver)
    now = dt.datetime.now(dt.UTC).isoformat()
    identifiers = {
        entity.temporary_id: canonical_id(entity.entity_type.value, entity.canonical_name)
        for entity in response.entities
    }
    with driver.session() as session:
        session.run(
            "MERGE (c:SourceChunk {chunk_id:$chunk}) SET c.document_id=$document, c.updated_at=$now, c.created_at=coalesce(c.created_at,$now)",
            chunk=chunk_id,
            document=document_id,
            now=now,
        ).consume()
        for entity in response.entities:
            session.run(
                """MERGE (n:Entity {id:$id}) SET n.entity_type=$type, n.canonical_name=$name,
            n.normalized_name=$normalized, n.aliases=$aliases, n.confidence=$confidence,
            n.source_document_ids=CASE WHEN $document IN coalesce(n.source_document_ids,[]) THEN n.source_document_ids ELSE coalesce(n.source_document_ids,[])+[$document] END,
            n.source_chunk_ids=CASE WHEN $chunk IN coalesce(n.source_chunk_ids,[]) THEN n.source_chunk_ids ELSE coalesce(n.source_chunk_ids,[])+[$chunk] END,
            n.created_at=coalesce(n.created_at,$now), n.updated_at=$now
            WITH n MATCH (c:SourceChunk {chunk_id:$chunk}) MERGE (n)-[r:SUPPORTED_BY {source_chunk_id:$chunk}]->(c)
            SET r.evidence_text=$evidence, r.confidence=$confidence, r.extraction_model=$model, r.prompt_version=$prompt, r.updated_at=$now, r.created_at=coalesce(r.created_at,$now)""",
                id=identifiers[entity.temporary_id],
                type=entity.entity_type.value,
                name=entity.canonical_name,
                normalized=normalized_name(entity.canonical_name),
                aliases=entity.aliases,
                confidence=entity.confidence,
                document=document_id,
                chunk=chunk_id,
                evidence=entity.evidence_text,
                model=model,
                prompt=PROMPT_VERSION,
                now=now,
            ).consume()
        for relationship in response.relationships:
            kind = relationship.relationship_type.value
            fact_id = hashlib.sha256(
                f"{identifiers[relationship.source_temporary_id]}|{kind}|{identifiers[relationship.target_temporary_id]}|{chunk_id}|{relationship.evidence_text}".encode()
            ).hexdigest()
            session.run(
                f"""MATCH (a:Entity {{id:$source}}),(b:Entity {{id:$target}})
            MERGE (a)-[r:{kind} {{fact_id:$fact}}]->(b)
            SET r.source_chunk_id=$chunk, r.evidence_text=$evidence, r.confidence=$confidence,
            r.extraction_model=$model, r.prompt_version=$prompt, r.updated_at=$now, r.created_at=coalesce(r.created_at,$now)""",
                source=identifiers[relationship.source_temporary_id],
                target=identifiers[relationship.target_temporary_id],
                fact=fact_id,
                chunk=chunk_id,
                evidence=relationship.evidence_text,
                confidence=relationship.confidence,
                model=model,
                prompt=PROMPT_VERSION,
                now=now,
            ).consume()
