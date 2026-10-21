# Streaming Operations — EDA and Data Quality

## Dataset and grain

- 344,075 immutable synthetic events from 4 source systems.
- Coverage: 2026-07-03 00:00:01+00:00 to 2026-07-05 23:59:54+00:00.
- One row per event; event IDs are unique and partitions are constrained to 0–11.

## Source profile

| Source | Events | Avg processing ms | Valid payload % |
|---|---:|---:|---:|
| booking_api | 61851 | 90.11 | 100.00 |
| fleet_telematics | 154517 | 90.23 | 100.00 |
| mobile_app | 92840 | 90.17 | 100.00 |
| payment_gateway | 34867 | 96.03 | 99.74 |

## Injected incident validation

- Payment p95 processing latency increased from **181.4 ms** to **766.1 ms**.
- Invalid-payload rate increased from **0.00%** to **13.80%**.
- Failure rate increased from **5.09%** to **6.44%**.

## Quality assessment

- Completeness, primary-key uniqueness, timestamp validity, accepted sources, positive latency, and partition range pass.
- The incident is intentional ground truth, enabling reproducible anomaly testing.
- Thresholds are illustrative; production SLOs require business ownership and historical calibration.
