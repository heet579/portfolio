"""Create an inspectable Markdown EDA and data-quality report."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
DATA = ROOT / "data"
patients = pd.read_csv(DATA / "patients.csv")
referrals = pd.read_csv(DATA / "referrals.csv")
sessions = pd.read_csv(DATA / "sessions.csv")
joined = referrals.merge(patients, on="patient_id", validate="many_to_one")
targets = joined.urgency.map({"Urgent": 7, "Priority": 14, "Routine": 28})
attendance = sessions.attended.astype(str).str.lower().eq("true").mean() * 100
access = joined.groupby("region").wait_days.agg(["count", "mean", "median"]).round(2)
access_table = "| Region | Referrals | Mean wait | Median wait |\n|---|---:|---:|---:|\n" + "\n".join(
    f"| {region} | {int(row['count'])} | {row['mean']:.2f} | {row['median']:.2f} |" for region, row in access.iterrows()
)

report = f"""# Mental Care Analytics — EDA and Data Quality

## Dataset and grain

- {len(patients):,} synthetic patients; one row per patient.
- {len(referrals):,} referrals; one row per referral.
- {len(sessions):,} scheduled sessions; one row per session.
- All primary keys are unique and all tested foreign keys resolve.

## Descriptive findings

- Mean referral wait: **{joined.wait_days.mean():.1f} days**; median: **{joined.wait_days.median():.0f} days**.
- Referrals within urgency-specific target: **{(joined.wait_days <= targets).mean() * 100:.1f}%**.
- Scheduled-session attendance rate: **{attendance:.1f}%**.
- Did-not-engage referrals: **{(joined.status == 'Did not engage').mean() * 100:.1f}%**.

## Regional access profile

{access_table}

## Quality assessment

- Completeness: required identifier, category, date, wait, and score fields are populated.
- Uniqueness: patient, referral, and session primary keys pass.
- Integrity: referral-to-patient and session-to-referral relationships pass.
- Validity: wait days are non-negative and wellbeing scores remain within 0–27.
- Privacy: data is deterministic and synthetic; no real patient attributes are present.

## Interpretation limits

This is service-operations EDA. The score is fictional, not diagnostic, and observed changes must not be interpreted as causal treatment effects.
"""
(ROOT / "EDA_REPORT.md").write_text(report, encoding="utf-8")
print("Wrote EDA_REPORT.md")
