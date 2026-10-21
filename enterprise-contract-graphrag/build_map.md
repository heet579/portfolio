# Enterprise Contract GraphRAG — System Map

```text
data/CUADv1.json
        |
        v
analyze_dataset.py --> data/clean/contracts.jsonl + annotations.jsonl
        |
        v
src/ingestion/cleaner.py + section_parser.py + chunker.py
        |
        +-------------------------+
        |                         |
        v                         v
PostgreSQL + pgvector       Constrained LLM extraction
documents + chunks          Pydantic + evidence validation
embeddings                  retry + cache + resolution
        |                         |
        |                         v
        |                    Neo4j provenance graph
        |                         |
        +------------+------------+
                     v
             Hybrid retrieval
                     |
                     v
       Grounded answer with chunk citations
                     |
              +------+------+
              v             v
           FastAPI       Streamlit
```

## Work surfaces

- `notebooks/`: experiments, explanation, and evaluation design
- `src/`: reusable application logic
- `tests/`: automated quality gates
- `reports/`: EDA and data-quality evidence
- `data/clean/`: verified input for ingestion

## Run immediately in demo mode

```powershell
Copy-Item .env.example .env
streamlit run streamlit_app.py
```

## Validate the pipeline

```powershell
python analyze_dataset.py
python scripts/ingest.py --limit 10 --dry-run
python -m pytest -q
ruff check .
mypy src scripts
```

## Run the production stack

Start Docker Desktop, change the local passwords and provider settings in
`.env`, set `DEMO_MODE=false`, then run:

```powershell
docker compose up -d --build
docker compose exec api python scripts/ingest.py --limit 10 --embed --extract --write-neo4j
```

Inspect the first ten contracts before scaling. Use the API at port 8000,
Streamlit at 8501, and Neo4j Browser at 7474.

## Deployment boundary

The codebase is deployment-ready for a container host. A public deployment
still needs an account, a public PostgreSQL/pgvector database, a reachable
Neo4j instance, model-provider secrets, and the final HTTPS dashboard URL.
Only after that URL exists should the portfolio project card link to it.

