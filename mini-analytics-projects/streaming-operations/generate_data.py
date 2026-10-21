"""Generate deterministic event-stream data with documented operational incidents."""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20260804
OUT = Path(__file__).parent / "data"


def generate() -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    start = pd.Timestamp("2026-07-03T00:00:00Z")
    minutes = pd.date_range(start, periods=3 * 24 * 60, freq="min")
    records = []
    event_id = 1
    sources = ["booking_api", "fleet_telematics", "payment_gateway", "mobile_app"]
    base_rates = {"booking_api": 16, "fleet_telematics": 40, "payment_gateway": 9, "mobile_app": 24}
    for timestamp in minutes:
        hour_factor = 0.55 + 0.8 * np.sin(np.pi * (timestamp.hour - 5) / 18) ** 2
        incident = pd.Timestamp("2026-07-04T09:00:00Z") <= timestamp < pd.Timestamp("2026-07-04T10:20:00Z")
        for source in sources:
            volume = int(rng.poisson(base_rates[source] * hour_factor))
            for _ in range(volume):
                invalid = source == "payment_gateway" and incident and rng.random() < 0.16
                processing_ms = max(15, rng.lognormal(4.4, 0.45) * (4.2 if incident and source == "payment_gateway" else 1))
                lag_seconds = max(0.1, rng.lognormal(0.7, 0.55) * (8 if incident and source == "payment_gateway" else 1))
                event_type = rng.choice(["created", "updated", "completed", "failed"], p=[0.31, 0.34, 0.30 if not invalid else 0.18, 0.05 if not invalid else 0.17])
                records.append({
                    "event_id": f"EVT-{event_id:09d}",
                    "event_time": timestamp + pd.to_timedelta(int(rng.integers(0, 60)), unit="s"),
                    "ingested_at": timestamp + pd.to_timedelta(float(lag_seconds), unit="s"),
                    "source": source,
                    "event_type": event_type,
                    "processing_ms": round(float(processing_ms), 1),
                    "payload_valid": not invalid,
                    "partition": int(event_id % 12),
                })
                event_id += 1
    return pd.DataFrame(records)


def validate(events: pd.DataFrame) -> None:
    assert events.event_id.is_unique
    assert events.event_time.notna().all()
    assert events.source.isin(["booking_api", "fleet_telematics", "payment_gateway", "mobile_app"]).all()
    assert (events.processing_ms > 0).all()
    assert (events.ingested_at >= events.event_time.dt.floor("min")).all()
    assert events.partition.between(0, 11).all()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    events = generate(); validate(events)
    events.to_csv(OUT / "events.csv", index=False)
    print({"events": len(events), "from": str(events.event_time.min()), "to": str(events.event_time.max())})
