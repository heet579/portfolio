from collections.abc import Generator

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.core.config import get_settings
from src.core.logging import configure_logging
from src.database.models import ChunkRecord, Document
from src.database.session import SessionLocal
from src.database.session import health as postgres_health
from src.graph.client import create_driver
from src.graph.client import health as neo4j_health
from src.ingestion.pipeline import ingest
from src.retrieval.models import Answer
from src.retrieval.service import ask

settings = get_settings()
configure_logging(settings.log_level)
app = FastAPI(title="Enterprise Contract Intelligence GraphRAG", version="1.0.0")


def session_dependency() -> Generator[Session, None, None]:
    with SessionLocal() as session:
        yield session


class QueryRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


class IngestRequest(BaseModel):
    limit: int = Field(default=10, ge=1, le=510)
    extract: bool = False
    embed: bool = False
    write_neo4j: bool = False
    dry_run: bool = False


@app.get("/health")
def health() -> dict[str, object]:
    if settings.demo_mode:
        return {"status": "ok", "mode": "demo", "postgres": "not required", "neo4j": "not required"}
    driver = create_driver(settings)
    try:
        return {
            "status": "ok",
            "mode": "production",
            "postgres": postgres_health(),
            "neo4j": neo4j_health(driver),
        }
    finally:
        driver.close()


@app.post("/query", response_model=Answer)
async def query(request: QueryRequest) -> Answer:
    return await ask(request.question, settings)


@app.post("/ingest")
async def run_ingestion(request: IngestRequest) -> dict[str, object]:
    if settings.demo_mode and not request.dry_run:
        raise HTTPException(status_code=409, detail="Set DEMO_MODE=false for database ingestion")
    result = await ingest(
        limit=request.limit,
        extract_facts=request.extract,
        embed=request.embed,
        graph=request.write_neo4j,
        dry_run=request.dry_run,
        settings=settings,
    )
    return result.__dict__


@app.get("/documents")
def documents(session: Session = Depends(session_dependency)) -> list[dict[str, object]]:
    if settings.demo_mode:
        return []
    return [
        {"id": row.id, "title": row.title, "content_hash": row.content_hash}
        for row in session.scalars(select(Document).order_by(Document.title))
    ]


@app.get("/documents/{document_id}/chunks")
def chunks(
    document_id: str, session: Session = Depends(session_dependency)
) -> list[dict[str, object]]:
    if settings.demo_mode:
        return []
    rows = session.scalars(
        select(ChunkRecord)
        .where(ChunkRecord.document_id == document_id)
        .order_by(ChunkRecord.character_start)
    )
    return [
        {
            "id": row.id,
            "section_path": row.section_path,
            "text": row.text,
            "token_count": row.token_count,
        }
        for row in rows
    ]
