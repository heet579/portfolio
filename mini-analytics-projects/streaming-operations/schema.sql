CREATE TABLE stream_events (
  event_id TEXT PRIMARY KEY,
  event_time TIMESTAMPTZ NOT NULL,
  ingested_at TIMESTAMPTZ NOT NULL,
  source TEXT NOT NULL,
  event_type TEXT NOT NULL,
  processing_ms NUMERIC NOT NULL CHECK (processing_ms > 0),
  payload_valid BOOLEAN NOT NULL,
  partition_id INTEGER NOT NULL CHECK (partition_id BETWEEN 0 AND 11)
);

CREATE INDEX idx_stream_event_time ON stream_events(event_time);
CREATE INDEX idx_stream_source_time ON stream_events(source, event_time);

-- Production equivalent: partition by event date and retain raw immutable events.

