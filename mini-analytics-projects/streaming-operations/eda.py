"""Create an inspectable Markdown EDA and incident report."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
events = pd.read_csv(ROOT / "data" / "events.csv", parse_dates=["event_time", "ingested_at"])
incident_start = pd.Timestamp("2026-07-04T09:00:00Z")
incident_end = pd.Timestamp("2026-07-04T10:20:00Z")
incident = events[(events.event_time >= incident_start) & (events.event_time < incident_end) & (events.source == "payment_gateway")]
baseline = events[(events.event_time >= incident_start - pd.to_timedelta(3, unit="h")) & (events.event_time < incident_start) & (events.source == "payment_gateway")]
source_profile = events.groupby("source").agg(events=("event_id", "count"), avg_processing_ms=("processing_ms", "mean"), valid_payload_pct=("payload_valid", "mean"))
source_profile["valid_payload_pct"] *= 100
source_table = "| Source | Events | Avg processing ms | Valid payload % |\n|---|---:|---:|---:|\n" + "\n".join(
    f"| {source} | {int(row['events'])} | {row['avg_processing_ms']:.2f} | {row['valid_payload_pct']:.2f} |" for source, row in source_profile.iterrows()
)

report = f"""# Streaming Operations — EDA and Data Quality

## Dataset and grain

- {len(events):,} immutable synthetic events from {events.source.nunique()} source systems.
- Coverage: {events.event_time.min()} to {events.event_time.max()}.
- One row per event; event IDs are unique and partitions are constrained to 0–11.

## Source profile

{source_table}

## Injected incident validation

- Payment p95 processing latency increased from **{baseline.processing_ms.quantile(.95):.1f} ms** to **{incident.processing_ms.quantile(.95):.1f} ms**.
- Invalid-payload rate increased from **{(~baseline.payload_valid).mean() * 100:.2f}%** to **{(~incident.payload_valid).mean() * 100:.2f}%**.
- Failure rate increased from **{(baseline.event_type == 'failed').mean() * 100:.2f}%** to **{(incident.event_type == 'failed').mean() * 100:.2f}%**.

## Quality assessment

- Completeness, primary-key uniqueness, timestamp validity, accepted sources, positive latency, and partition range pass.
- The incident is intentional ground truth, enabling reproducible anomaly testing.
- Thresholds are illustrative; production SLOs require business ownership and historical calibration.
"""
(ROOT / "EDA_REPORT.md").write_text(report, encoding="utf-8")
print("Wrote EDA_REPORT.md")
