from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from vector_rag import ask, build_evidence

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "events.csv"


@st.cache_data
def load_events():
    if not DATA.exists():
        from generate_data import OUT, generate, validate
        events = generate(); validate(events); OUT.mkdir(parents=True, exist_ok=True); events.to_csv(DATA, index=False)
    return pd.read_csv(DATA, parse_dates=["event_time", "ingested_at"])


st.set_page_config(page_title="Streaming Operations", page_icon="↯", layout="wide")
events = load_events()
st.title("Real-Time Streaming Operations")
st.caption("Replayable synthetic event stream · documented incident · UTC timestamps")

source_options = sorted(events.source.unique())
sources = st.sidebar.multiselect("Source systems", source_options, default=source_options)
window = st.sidebar.slider("Replay window (hours)", 6, 168, 48)
end = events.event_time.max()
view = events[(events.source.isin(sources)) & (events.event_time >= end - pd.Timedelta(hours=window))].copy()
view["lag_seconds"] = (view.ingested_at - view.event_time.dt.floor("min")).dt.total_seconds()

throughput = len(view) / max(window * 60, 1)
failure = (view.event_type == "failed").mean() * 100
validity = view.payload_valid.mean() * 100
p95 = view.processing_ms.quantile(.95)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Events/min", f"{throughput:.1f}")
c2.metric("p95 processing", f"{p95:.0f} ms")
c3.metric("Failure rate", f"{failure:.2f}%")
c4.metric("Valid payloads", f"{validity:.2f}%")

minute = view.set_index("event_time").groupby("source").resample("15min").agg(events=("event_id", "count"), p95_ms=("processing_ms", lambda s: s.quantile(.95)), invalid=("payload_valid", lambda s: (~s).mean() * 100)).reset_index()
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Live pulse", "Reliability", "Incident review", "Ask the stream", "Data quality"])
with tab1:
    st.plotly_chart(px.line(minute, x="event_time", y="events", color="source", title="15-minute event throughput"), use_container_width=True)
    st.plotly_chart(px.line(minute, x="event_time", y="p95_ms", color="source", title="p95 processing latency"), use_container_width=True)
with tab2:
    reliability = view.groupby("source", as_index=False).agg(events=("event_id", "count"), valid_pct=("payload_valid", "mean"), avg_ms=("processing_ms", "mean"))
    reliability["valid_pct"] *= 100
    st.dataframe(reliability.style.format({"valid_pct": "{:.2f}%", "avg_ms": "{:.1f}"}), use_container_width=True)
    st.plotly_chart(px.bar(reliability, x="source", y="valid_pct", range_y=[95, 100], title="Payload validity by source"), use_container_width=True)
with tab3:
    incident_start = pd.Timestamp("2026-07-04T09:00:00Z")
    incident_end = pd.Timestamp("2026-07-04T10:20:00Z")
    incident = events[(events.event_time >= incident_start) & (events.event_time < incident_end) & (events.source == "payment_gateway")]
    baseline = events[(events.event_time >= incident_start - pd.Timedelta(hours=3)) & (events.event_time < incident_start) & (events.source == "payment_gateway")]
    summary = pd.DataFrame({
        "period": ["Pre-incident baseline", "Incident"],
        "events": [len(baseline), len(incident)],
        "p95_processing_ms": [baseline.processing_ms.quantile(.95), incident.processing_ms.quantile(.95)],
        "invalid_payload_pct": [(~baseline.payload_valid).mean() * 100, (~incident.payload_valid).mean() * 100],
        "failure_pct": [(baseline.event_type == "failed").mean() * 100, (incident.event_type == "failed").mean() * 100],
    })
    st.error("Detected: payment_gateway breached latency and payload-validity thresholds on 4 July, 09:00 UTC.")
    st.dataframe(summary.style.format({"p95_processing_ms": "{:.1f}", "invalid_payload_pct": "{:.2f}%", "failure_pct": "{:.2f}%"}), use_container_width=True, hide_index=True)
    st.markdown("**Recommended response:** quarantine invalid payment events, preserve offsets for replay, and fail over confirmation traffic while the producer schema is checked.")
with tab4:
    st.subheader("Vector-RAG incident assistant")
    st.caption("Questions retrieve 30-minute event summaries using deterministic local vectors. Answers cite the exact source window and never call an external model.")
    question = st.text_input("Ask an operational question", "Which source had invalid payloads during the incident?")
    examples = st.columns(3)
    if examples[0].button("Find the latency spike", use_container_width=True): question = "Where was the largest latency spike?"
    if examples[1].button("Explain payment failures", use_container_width=True): question = "What happened to payment gateway failures?"
    if examples[2].button("Check healthy sources", use_container_width=True): question = "Which source remained normal?"
    evidence_index = build_evidence(events)
    result = ask(question, evidence_index)
    st.markdown(f"**Answer:** {result['answer']}")
    st.progress(result["confidence"] / 100, text=f"Retrieval confidence: {result['confidence']}%")
    for item in result["evidence"]:
        with st.expander(item["id"]): st.code(item["text"])
    st.info("This assistant answers only from the generated event evidence. It returns insufficient evidence for unrelated questions.")
with tab5:
    checks = pd.DataFrame([
        ["Event IDs unique", events.event_id.is_unique],
        ["Required timestamps complete", events[["event_time", "ingested_at"]].notna().all().all()],
        ["Known source values", events.source.isin(source_options).all()],
        ["Positive processing latency", (events.processing_ms > 0).all()],
        ["Partitions in 0–11", events.partition.between(0, 11).all()],
    ], columns=["check", "passed"])
    st.dataframe(checks, use_container_width=True, hide_index=True)
    st.caption("Thresholds are illustrative portfolio rules, not production service-level objectives.")
