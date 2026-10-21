"""Generate a deterministic, privacy-safe mental-care service dataset."""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20260803
OUT = Path(__file__).parent / "data"


def generate() -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(SEED)
    n_patients = 1200
    patient_ids = [f"PAT-{i:05d}" for i in range(1, n_patients + 1)]
    regions = rng.choice(["North", "Central", "South", "West"], n_patients, p=[0.22, 0.34, 0.27, 0.17])
    age_band = rng.choice(["18-24", "25-34", "35-44", "45-54", "55+"], n_patients, p=[0.18, 0.27, 0.23, 0.18, 0.14])
    patients = pd.DataFrame({
        "patient_id": patient_ids,
        "age_band": age_band,
        "region": regions,
        "preferred_channel": rng.choice(["In person", "Video", "Phone"], n_patients, p=[0.56, 0.31, 0.13]),
        "registered_date": pd.Timestamp("2024-01-01") + pd.to_timedelta(rng.integers(0, 680, n_patients), unit="D"),
    })

    clinicians = pd.DataFrame({
        "clinician_id": [f"CLN-{i:03d}" for i in range(1, 49)],
        "specialty": np.resize(["Psychologist", "Counsellor", "Social worker", "Psychiatrist"], 48),
        "region": np.resize(["Central", "North", "South", "West"], 48),
        "weekly_capacity": rng.integers(20, 36, 48),
    })

    n_referrals = 2100
    referral_patients = rng.choice(patient_ids, n_referrals, replace=True)
    referral_date = pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, n_referrals), unit="D")
    urgency = rng.choice(["Routine", "Priority", "Urgent"], n_referrals, p=[0.62, 0.28, 0.10])
    base_wait = np.select([urgency == "Urgent", urgency == "Priority"], [4, 11], default=24)
    wait_days = np.maximum(1, np.rint(base_wait + rng.normal(0, 5, n_referrals))).astype(int)
    status = rng.choice(["Completed", "Active", "Did not engage"], n_referrals, p=[0.67, 0.24, 0.09])
    referrals = pd.DataFrame({
        "referral_id": [f"REF-{i:06d}" for i in range(1, n_referrals + 1)],
        "patient_id": referral_patients,
        "referral_date": referral_date,
        "urgency": urgency,
        "presenting_need": rng.choice(["Anxiety", "Depression", "Stress", "Trauma", "Other"], n_referrals, p=[0.31, 0.27, 0.20, 0.13, 0.09]),
        "wait_days": wait_days,
        "status": status,
    })

    session_counts = np.where(status == "Completed", rng.integers(3, 11, n_referrals), rng.integers(0, 5, n_referrals))
    rows = []
    session_no = 1
    for idx, count in enumerate(session_counts):
        start = referral_date[idx] + pd.to_timedelta(int(wait_days[idx]), unit="D")
        baseline = float(np.clip(rng.normal(15.2, 3.3), 5, 24))
        for visit in range(int(count)):
            improvement = visit * rng.uniform(0.5, 1.1)
            rows.append({
                "session_id": f"SES-{session_no:07d}",
                "referral_id": f"REF-{idx + 1:06d}",
                "clinician_id": f"CLN-{rng.integers(1, 49):03d}",
                "session_date": start + pd.to_timedelta(visit * 7 + int(rng.integers(-1, 2)), unit="D"),
                "channel": rng.choice(["In person", "Video", "Phone"], p=[0.58, 0.31, 0.11]),
                "attended": bool(rng.random() > 0.105),
                "wellbeing_score": round(float(np.clip(baseline - improvement + rng.normal(0, 1.2), 0, 27)), 1),
            })
            session_no += 1
    sessions = pd.DataFrame(rows)
    return {"patients": patients, "clinicians": clinicians, "referrals": referrals, "sessions": sessions}


def validate(tables: dict[str, pd.DataFrame]) -> None:
    assert tables["patients"]["patient_id"].is_unique
    assert tables["referrals"]["referral_id"].is_unique
    assert tables["sessions"]["session_id"].is_unique
    assert tables["referrals"]["patient_id"].isin(tables["patients"]["patient_id"]).all()
    assert tables["sessions"]["referral_id"].isin(tables["referrals"]["referral_id"]).all()
    assert tables["sessions"]["wellbeing_score"].between(0, 27).all()
    assert (tables["referrals"]["wait_days"] >= 0).all()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    generated = generate()
    validate(generated)
    for name, table in generated.items():
        table.to_csv(OUT / f"{name}.csv", index=False)
    print({name: len(table) for name, table in generated.items()})
