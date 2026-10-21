# Portfolio Analytics Mini-Projects

Two reproducible, recruiter-facing analytics projects built with deterministic synthetic data. No patient, employer, customer, or commercially sensitive data is used.

## Projects

1. `mental-care-analytics`: relational mental-care service model, cohort EDA, access and outcome metrics, SQL analysis, quality controls, and Streamlit dashboard.
2. `streaming-operations`: replayable event stream, freshness and data-quality monitoring, operational anomaly detection, SQL analysis, and Streamlit command centre.

## Run

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
python mental-care-analytics/generate_data.py
streamlit run mental-care-analytics/app.py
```

Run the second dashboard with `streamlit run streaming-operations/app.py`.

Windows users can alternatively run `run_mental_care.ps1` or `run_streaming.ps1` after installing the requirements.

Both generators use fixed random seeds, documented assumptions, stable identifiers, and automated validation.
