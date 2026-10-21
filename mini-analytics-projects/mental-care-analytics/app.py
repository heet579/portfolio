from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from access_control import ROLES, permitted_view, run_safe_analysis

ROOT = Path(__file__).parent
DATA = ROOT / "data"


@st.cache_data
def load_data():
    if not (DATA / "patients.csv").exists():
        from generate_data import OUT, generate, validate
        tables = generate(); validate(tables); OUT.mkdir(parents=True, exist_ok=True)
        for name, table in tables.items(): table.to_csv(OUT / f"{name}.csv", index=False)
    patients = pd.read_csv(DATA / "patients.csv")
    referrals = pd.read_csv(DATA / "referrals.csv", parse_dates=["referral_date"])
    sessions = pd.read_csv(DATA / "sessions.csv", parse_dates=["session_date"])
    return patients, referrals, sessions


st.set_page_config(page_title="Mental Care Analytics", page_icon="◉", layout="wide")
patients, referrals, sessions = load_data()
joined = referrals.merge(patients, on="patient_id", how="left")

st.title("Mental Care Service Intelligence")
st.caption("Privacy-safe synthetic data · descriptive service analytics · not clinical guidance")

role = st.sidebar.selectbox("Demo access role", list(ROLES), help="Changes which data grain is visible in the SQL lab.")
st.sidebar.caption(ROLES[role])
regions = st.sidebar.multiselect("Region", sorted(joined.region.unique()), default=sorted(joined.region.unique()))
urgencies = st.sidebar.multiselect("Urgency", ["Routine", "Priority", "Urgent"], default=["Routine", "Priority", "Urgent"])
filtered = joined[joined.region.isin(regions) & joined.urgency.isin(urgencies)]
filtered_sessions = sessions[sessions.referral_id.isin(filtered.referral_id)]

attendance = filtered_sessions.attended.mean() * 100 if len(filtered_sessions) else 0
within_target = ((filtered.wait_days <= filtered.urgency.map({"Urgent": 7, "Priority": 14, "Routine": 28}))).mean() * 100
c1, c2, c3, c4 = st.columns(4)
c1.metric("Referrals", f"{len(filtered):,}")
c2.metric("Average wait", f"{filtered.wait_days.mean():.1f} days")
c3.metric("Within urgency target", f"{within_target:.1f}%")
c4.metric("Session attendance", f"{attendance:.1f}%")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Access", "Engagement", "Outcomes", "SQL + access lab", "Data quality"])
with tab1:
    access = filtered.groupby(["region", "urgency"], as_index=False).agg(referrals=("referral_id", "count"), avg_wait=("wait_days", "mean"))
    st.plotly_chart(px.bar(access, x="region", y="avg_wait", color="urgency", barmode="group", title="Average wait by region and urgency"), use_container_width=True)
    st.dataframe(access.style.format({"avg_wait": "{:.1f}"}), use_container_width=True)
with tab2:
    channel = filtered_sessions.groupby("channel", as_index=False).agg(sessions=("session_id", "count"), attendance=("attended", "mean"))
    channel["attendance"] *= 100
    st.plotly_chart(px.bar(channel, x="channel", y="attendance", text_auto=".1f", title="Attendance rate by channel"), use_container_width=True)
with tab3:
    attended = filtered_sessions[filtered_sessions.attended].sort_values("session_date")
    scores = attended.groupby("referral_id").wellbeing_score.agg(first="first", latest="last", sessions="size").reset_index()
    scores["improvement"] = scores["first"] - scores["latest"]
    st.metric("Average observed score improvement", f"{scores.improvement.mean():.2f} points")
    st.plotly_chart(px.histogram(scores, x="improvement", nbins=30, title="Distribution of observed score change"), use_container_width=True)
    st.info("Descriptive association only: score change is not a causal treatment effect.")
with tab4:
    st.subheader("Role-aware SQL exploration")
    st.caption("Choose a role in the sidebar. The UI mirrors the grants, views and row-level policies in postgres_access_control.sql.")
    clinician_id = st.selectbox("Clinician identity", sorted(sessions.clinician_id.unique()), disabled=role != "Clinician")
    visible = permitted_view(role, patients, referrals, sessions, clinician_id)
    analysis = st.selectbox("Approved analysis", ["Preview permitted rows", "Access by urgency", "Regional workload"])
    result = run_safe_analysis(analysis, visible)
    st.dataframe(result, use_container_width=True, hide_index=True)
    if role == "Administrator": st.warning("Administrator access is shown only because all records are synthetic. Production access should be time-limited and audited.")
    elif role == "Clinician": st.info(f"Row-level policy scope: sessions assigned to {clinician_id}.")
    else: st.success("Patient identifiers and session-level clinical scores are excluded from this role.")
    with st.expander("SQL design used"):
        st.code((ROOT / "postgres_access_control.sql").read_text(encoding="utf-8"), language="sql")
with tab5:
    checks = pd.DataFrame([
        ["Patient primary key unique", patients.patient_id.is_unique],
        ["Referral primary key unique", referrals.referral_id.is_unique],
        ["Session primary key unique", sessions.session_id.is_unique],
        ["Referral foreign keys valid", referrals.patient_id.isin(patients.patient_id).all()],
        ["Scores in 0–27 range", sessions.wellbeing_score.between(0, 27).all()],
    ], columns=["check", "passed"])
    st.dataframe(checks, use_container_width=True, hide_index=True)
    st.caption(f"Generated with fixed seed 20260803 · {len(patients):,} patients · {len(sessions):,} sessions")
