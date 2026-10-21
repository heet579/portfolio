from sqlalchemy import select

from src.core.config import Settings
from src.database.models import ChunkRecord, Document
from src.database.session import SessionLocal
from src.graph.client import create_driver
from src.providers import ModelProvider
from src.retrieval.models import Answer, Evidence


async def vector_retrieve(
    question: str, settings: Settings, provider: ModelProvider, top_k: int
) -> list[Evidence]:
    vector = (await provider.embed([question]))[0]
    with SessionLocal() as session:
        distance = ChunkRecord.embedding.cosine_distance(vector)
        rows = session.execute(
            select(ChunkRecord, Document, distance.label("distance"))
            .join(Document, Document.id == ChunkRecord.document_id)
            .where(ChunkRecord.embedding.is_not(None))
            .order_by(distance)
            .limit(top_k)
        ).all()
    return [
        Evidence(
            chunk_id=chunk.id,
            document_id=chunk.document_id,
            title=document.title,
            section_path=chunk.section_path,
            text=chunk.text,
            score=max(0, 1 - float(distance)),
            source="pgvector",
        )
        for chunk, document, distance in rows
    ]


def graph_chunk_ids(question: str, settings: Settings, limit: int) -> list[str]:
    names = [term for term in question.split() if len(term) > 3]
    driver = create_driver(settings)
    try:
        with driver.session() as session:
            records = session.run(
                """MATCH (e:Entity)-[:SUPPORTED_BY]->(c:SourceChunk)
            WHERE any(term IN $terms WHERE toLower(e.canonical_name) CONTAINS toLower(term))
            RETURN DISTINCT c.chunk_id AS chunk_id LIMIT $limit""",
                terms=names,
                limit=limit,
            )
            return [record["chunk_id"] for record in records]
    finally:
        driver.close()


async def answer(question: str, settings: Settings) -> Answer:
    provider = ModelProvider(settings)
    vector = await vector_retrieve(question, settings, provider, settings.retrieval_top_k)
    graph_ids = set(graph_chunk_ids(question, settings, settings.retrieval_top_k))
    combined = [
        item.model_copy(
            update={
                "score": min(1, item.score + (0.15 if item.chunk_id in graph_ids else 0)),
                "source": "hybrid" if item.chunk_id in graph_ids else item.source,
            }
        )
        for item in vector
    ]
    combined.sort(key=lambda item: item.score, reverse=True)
    context = "\n\n".join(f"[{item.chunk_id}] {item.text}" for item in combined)
    generated = await provider.answer(question, context)
    return Answer(
        question=question, answer=generated, evidence=combined, mode="hybrid graph + vector"
    )
