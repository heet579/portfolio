# Real-Time Streaming Operations

## Question

Can an operations team detect a source incident early, quantify its downstream impact, and distinguish latency from data-quality failure?

## Data

A deterministic three-day event replay from four fictional systems. The generator injects one documented payment-gateway incident on 4 July 2026, 09:00–10:20 UTC, increasing latency, invalid payloads, and failed events.

## Grain

One row per immutable event, with event time, ingestion time, source, type, processing latency, validity, and partition.

## EDA and metrics

- throughput: events per minute and source contribution
- reliability: failure percentage and payload validity
- latency: processing p50/p95 and ingestion lag
- freshness: most recent event by source
- incident detection: rolling failure/invalid rates compared with documented thresholds
- vector RAG: deterministic hashed embeddings over 30-minute evidence windows, semantic retrieval, cited operational answers, and grounded refusal

## Architecture represented

`Producers → Kafka topics → validation/stream processing → warehouse → operational dashboard`

The local app replays a static extract to remain reproducible. A production implementation would consume Kafka continuously, checkpoint offsets, quarantine invalid payloads, and expose aggregated serving tables.

## Run

```bash
python generate_data.py
streamlit run app.py
```
