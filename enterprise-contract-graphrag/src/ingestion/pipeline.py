import asyncio
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from src.core.config import Settings, get_settings
from src.database.models import (
    ChunkRecord,
    Document,
    EntityRecord,
    ExtractionRun,
    RelationshipRecord,
)
from src.database.session import SessionLocal
from src.extraction.cache import FileCache, cache_key
from src.extraction.extractor import extract
from src.extraction.resolution import normalized_name
from src.graph.client import create_driver
from src.graph.writer import write as write_graph
from src.ingestion.chunker import chunk_contract
from src.providers import ModelProvider


@dataclass(frozen=True)
class IngestionResult:
    documents: int
    chunks: int
    extractions_succeeded: int
    extractions_failed: int
    embeddings_succeeded: int


async def ingest(
    limit: int = 10,
    extract_facts: bool = False,
    embed: bool = False,
    graph: bool = False,
    dry_run: bool = False,
    settings: Settings | None = None,
    clean_path: Path = Path("data/clean/contracts.jsonl"),
) -> IngestionResult:
    settings = settings or get_settings()
    records: list[dict[str, object]] = []
    with clean_path.open(encoding="utf-8") as source:
        for line in source:
            if line.strip() and len(records) < limit:
                records.append(json.loads(line))
    prepared = [
        (
            record,
            chunk_contract(
                str(record["text"]), settings.chunk_target_tokens, settings.chunk_overlap_tokens
            ),
        )
        for record in records
    ]
    if dry_run:
        return IngestionResult(len(prepared), sum(len(chunks) for _, chunks in prepared), 0, 0, 0)

    provider = ModelProvider(settings) if extract_facts or embed else None
    neo4j = create_driver(settings) if graph else None
    extraction_success = extraction_failed = embedding_success = 0
    for record, chunks in prepared:
        with SessionLocal() as session:
            statement = insert(Document).values(
                id=record["document_id"],
                title=record["title"],
                content_hash=record["content_hash"],
                source_dataset="CUAD",
                metadata={"clause_categories": record["clause_categories"]},
            )
            session.execute(
                statement.on_conflict_do_update(
                    index_elements=[Document.id],
                    set_={
                        "title": statement.excluded.title,
                        "metadata": statement.excluded.metadata,
                    },
                )
            )
            for chunk in chunks:
                chunk_statement = insert(ChunkRecord).values(
                    id=chunk.chunk_id,
                    document_id=chunk.document_id,
                    section_path=list(chunk.section_path),
                    text=chunk.text,
                    token_count=chunk.token_count,
                    character_start=chunk.character_start,
                    character_end=chunk.character_end,
                    previous_chunk_id=chunk.previous_chunk_id,
                    next_chunk_id=chunk.next_chunk_id,
                    chunk_hash=chunk.chunk_hash,
                    metadata={},
                )
                session.execute(
                    chunk_statement.on_conflict_do_update(
                        index_elements=[ChunkRecord.id],
                        set_={
                            "text": chunk_statement.excluded.text,
                            "section_path": chunk_statement.excluded.section_path,
                            "token_count": chunk_statement.excluded.token_count,
                        },
                    )
                )
            session.commit()
        if embed and provider:
            vectors = await provider.embed([chunk.text for chunk in chunks])
            with SessionLocal() as session:
                for chunk, vector in zip(chunks, vectors, strict=True):
                    row = session.get(ChunkRecord, chunk.chunk_id)
                    if row:
                        row.embedding, row.embedding_model = vector, settings.embedding_model
                        embedding_success += 1
                session.commit()
        if extract_facts and provider:
            for chunk in chunks:
                response, _attempts, _errors = await extract(
                    settings,
                    provider,
                    FileCache(),
                    str(record["title"]),
                    chunk.section_path,
                    chunk.chunk_id,
                    chunk.text,
                )
                if response:
                    extraction_success += 1
                    key = cache_key(chunk.text, settings.llm_model)
                    with SessionLocal() as session:
                        existing = session.scalar(
                            select(ExtractionRun).where(ExtractionRun.cache_key == key)
                        )
                        if existing is None:
                            run_record = ExtractionRun(
                                chunk_id=chunk.chunk_id,
                                cache_key=key,
                                model=settings.llm_model,
                                status="completed",
                                attempts=_attempts,
                                raw_response=response.model_dump(mode="json"),
                                errors=[{"message": error} for error in _errors],
                            )
                            session.add(run_record)
                            session.flush()
                            entity_ids: dict[str, str] = {}
                            for entity in response.entities:
                                row_id = hashlib.sha256(
                                    f"{key}|{entity.temporary_id}".encode()
                                ).hexdigest()[:32]
                                entity_ids[entity.temporary_id] = row_id
                                session.add(
                                    EntityRecord(
                                        id=row_id,
                                        extraction_run_id=run_record.id,
                                        entity_type=entity.entity_type.value,
                                        canonical_name=entity.canonical_name,
                                        normalized_name=normalized_name(entity.canonical_name),
                                        aliases=entity.aliases,
                                        description=entity.description,
                                        chunk_id=chunk.chunk_id,
                                        evidence_text=entity.evidence_text,
                                        confidence=entity.confidence,
                                    )
                                )
                            session.flush()
                            for relationship in response.relationships:
                                relationship_id = hashlib.sha256(
                                    (
                                        f"{key}|{relationship.source_temporary_id}|"
                                        f"{relationship.relationship_type.value}|"
                                        f"{relationship.target_temporary_id}"
                                    ).encode()
                                ).hexdigest()[:32]
                                session.add(
                                    RelationshipRecord(
                                        id=relationship_id,
                                        extraction_run_id=run_record.id,
                                        source_entity_id=entity_ids[
                                            relationship.source_temporary_id
                                        ],
                                        relationship_type=relationship.relationship_type.value,
                                        target_entity_id=entity_ids[
                                            relationship.target_temporary_id
                                        ],
                                        chunk_id=chunk.chunk_id,
                                        evidence_text=relationship.evidence_text,
                                        confidence=relationship.confidence,
                                    )
                                )
                            session.commit()
                    if neo4j:
                        write_graph(
                            neo4j, chunk.document_id, chunk.chunk_id, settings.llm_model, response
                        )
                else:
                    extraction_failed += 1
                    key = cache_key(chunk.text, settings.llm_model)
                    with SessionLocal() as session:
                        existing = session.scalar(
                            select(ExtractionRun).where(ExtractionRun.cache_key == key)
                        )
                        if existing is None:
                            session.add(
                                ExtractionRun(
                                    chunk_id=chunk.chunk_id,
                                    cache_key=key,
                                    model=settings.llm_model,
                                    status="extraction_failed",
                                    attempts=_attempts,
                                    raw_response=None,
                                    errors=[{"message": error} for error in _errors],
                                )
                            )
                            session.commit()
    if neo4j:
        neo4j.close()
    return IngestionResult(
        len(prepared),
        sum(len(chunks) for _, chunks in prepared),
        extraction_success,
        extraction_failed,
        embedding_success,
    )


def run(
    limit: int = 10,
    extract_facts: bool = False,
    embed: bool = False,
    graph: bool = False,
    dry_run: bool = False,
    settings: Settings | None = None,
    clean_path: Path = Path("data/clean/contracts.jsonl"),
) -> IngestionResult:
    return asyncio.run(ingest(limit, extract_facts, embed, graph, dry_run, settings, clean_path))
