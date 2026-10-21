"""Role-aware projections for the portfolio UI; mirrors the PostgreSQL design."""

import pandas as pd

ROLES = {
    "Service analyst": "Aggregated, de-identified service metrics only",
    "Clinician": "Synthetic sessions assigned to one clinician",
    "Quality auditor": "Aggregated metrics and validation results",
    "Administrator": "All synthetic tables for demonstration",
}


def permitted_view(role: str, patients: pd.DataFrame, referrals: pd.DataFrame, sessions: pd.DataFrame, clinician_id: str = "CLN-001") -> pd.DataFrame:
    if role == "Clinician":
        assigned = sessions[sessions.clinician_id == clinician_id]
        return assigned.merge(referrals[["referral_id", "urgency", "presenting_need", "status"]], on="referral_id", how="left")
    joined = referrals.merge(patients[["patient_id", "region", "age_band"]], on="patient_id", how="left")
    if role in {"Service analyst", "Quality auditor"}:
        aggregate = joined.groupby(["region", "age_band", "urgency"], as_index=False).agg(
            referrals=("referral_id", "count"), avg_wait_days=("wait_days", "mean")
        )
        return aggregate
    return joined


def run_safe_analysis(name: str, view: pd.DataFrame) -> pd.DataFrame:
    if name == "Access by urgency" and "urgency" in view:
        measures = {"referrals": "sum"} if "referrals" in view else {"referral_id": "count"}
        if "avg_wait_days" in view: measures["avg_wait_days"] = "mean"
        elif "wait_days" in view: measures["wait_days"] = "mean"
        return view.groupby("urgency", as_index=False).agg(measures)
    if name == "Regional workload" and "region" in view:
        value = "referrals" if "referrals" in view else "referral_id"
        operation = "sum" if value == "referrals" else "count"
        return view.groupby("region", as_index=False).agg(value=(value, operation))
    return view.head(100)

