# Enterprise Contract Intelligence GraphRAG

The Streamlit workspace also supports session-only user document uploads and optional official-source snapshots from SEC EDGAR and World Bank APIs. It remains a grounded retrieval system: missing evidence produces a refusal rather than an invented enterprise answer.

A portfolio-grade contract intelligence application built over the official
CUAD commercial-contract dataset. It combines section-aware contract chunks,
pgvector similarity search, a provenance-aware Neo4j graph, and grounded answer
generation with inspectable citations.

The application has two operating modes:

- **Demo mode:** works immediately without databases or API keys. It performs
  deterministic lexical retrieval over the first 30 cleaned CUAD contracts.
- **Production mode:** stores chunks and embeddings in PostgreSQL/pgvector,
  extracts constrained graph facts with an OpenAI-compatible model, writes them
  to Neo4j, and combines vector retrieval with graph evidence.

```mermaid
flowchart LR
    A[CUAD Contracts] --> B[Cleaning and EDA]
    B --> C[Legal Section Parser]
    C --> D[Stable Linked Chunks]
    D --> E[(PostgreSQL + pgvector)]
    D --> F[Constrained LLM Extraction]
    F --> G[Pydantic and Evidence Validation]
    G --> H[(Neo4j)]
    E --> I[Vector Retrieval]
    H --> J[Graph Retrieval]
    I --> K[Hybrid Reranking]
    J --> K
    K --> L[Grounded Answer + Citations]
    L --> M[FastAPI]
    M --> N[Streamlit]
```

## Repository guide

- `notebooks/` — executed EDA, chunking, extraction, and evaluation experiments
- `src/ingestion/` — loading, cleaning, sections, chunks, and ingestion
- `src/extraction/` — ontology, schemas, validation, prompting, retries, cache
- `src/database/` — SQLAlchemy PostgreSQL/pgvector models
- `src/graph/` — Neo4j constraints and idempotent provenance writes
- `src/retrieval/` — demo retrieval and production hybrid RAG
- `src/api/` — operational FastAPI application
- `streamlit_app.py` — recruiter-facing evidence interface
- `tests/` — deterministic pipeline, extraction, and retrieval tests

## Run the recruiter demo

```powershell
python -m pip install -r requirements.txt
Copy-Item .env.example .env
streamlit run streamlit_app.py
```

Keep `DEMO_MODE=true`. Open `http://localhost:8501`. No keys or databases are
required. The UI clearly labels that it is a research prototype and not legal advice.

## Inspect and test

```powershell
python rag.py stats
python analyze_dataset.py
python scripts/ingest.py --limit 10 --dry-run
python -m pytest -q
```

## Run the production stack

1. Copy `.env.example` to `.env`.
2. Replace both database passwords.
3. Set `DEMO_MODE=false`.
4. Configure `LLM_*` and `EMBEDDING_*` for any OpenAI-compatible provider.
5. Start Docker Desktop.

```powershell
docker compose up -d --build
docker compose exec api python scripts/ingest.py --limit 10 --embed --extract --write-neo4j
```

Services:

- FastAPI and OpenAPI: `http://localhost:8000/docs`
- Streamlit: `http://localhost:8501`
- Neo4j Browser: `http://localhost:7474`
- PostgreSQL: `localhost:5432`

Process ten contracts first. Increase the limit only after inspecting extraction
quality, token use, latency, cost, and graph duplication.

## Safety and quality controls

- Strict entity and relationship enums
- Pydantic rejection of unknown fields and ontology values
- Exact or close source-evidence validation
- Relationship endpoint and type compatibility validation
- Three-attempt exponential retry policy
- Successful-result cache keyed by text, model, ontology, and prompt version
- Stable document, chunk, entity, and graph-fact IDs
- Neo4j `MERGE` writes and source-chunk provenance
- “Insufficient evidence” instruction for generated answers
- Contract-level train/test separation in CUAD

## Evaluation

Use `data/clean/annotations.jsonl` to build category-stratified questions. Track:

- Recall@5 and Recall@10
- Mean reciprocal rank
- Citation precision
- Grounded-answer rate and unsupported-claim rate
- Extraction success and rejection rates
- P50/P95 latency and cost per question

Compare vector-only, graph-only, and hybrid retrieval on the same question set.

## Known limitations

- Demo mode is lexical, covers 30 contracts, and does not claim semantic reasoning.
- Production extraction requires provider credentials and incurs model cost.
- CUAD labels are clause-review annotations, not a complete legal ontology.
- PDF page mapping is unavailable in the downloaded annotation-oriented archive.
- This system supports research and document navigation; it is not legal advice.

## Deployment

Deploy the API and dashboard to a container platform that supports persistent
PostgreSQL and Neo4j connectivity. Store secrets in the platform, not Git. Once
the dashboard has a public HTTPS URL, link that URL from the portfolio project card.
