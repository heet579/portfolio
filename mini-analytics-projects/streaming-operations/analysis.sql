SELECT DATE_TRUNC('hour', event_time) AS hour, source,
       COUNT(*) AS events,
       ROUND(AVG(processing_ms), 1) AS avg_processing_ms,
       PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY processing_ms) AS p95_processing_ms
FROM stream_events GROUP BY 1, 2 ORDER BY 1, 2;

SELECT source,
       ROUND(100.0 * AVG(CASE WHEN payload_valid THEN 1 ELSE 0 END), 2) AS valid_payload_pct,
       ROUND(100.0 * AVG(CASE WHEN event_type = 'failed' THEN 1 ELSE 0 END), 2) AS failure_pct
FROM stream_events GROUP BY source ORDER BY source;

SELECT source,
       EXTRACT(EPOCH FROM MAX(ingested_at - event_time)) AS max_ingestion_lag_seconds
FROM stream_events GROUP BY source;

