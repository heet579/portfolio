# Mental Care Service Analytics

## Question

Where are access delays, disengagement risk, and weaker outcomes concentrated—and which operational response should service leaders prioritise?

## Data

Deterministic synthetic data representing 1,200 de-identified patients, 48 clinicians, 2,100 referrals, and longitudinal sessions. Distributions are plausible demonstrations, not clinical benchmarks. `wellbeing_score` is a fictional 0–27 severity-like measure and must not be interpreted diagnostically.

## Grain

- `patients`: one row per synthetic patient
- `clinicians`: one row per clinician
- `referrals`: one row per service referral
- `sessions`: one row per scheduled care session

## EDA and metrics

- access: average/median wait days and percentage within target by urgency
- engagement: attendance rate and did-not-engage share
- outcomes: change between first and latest attended wellbeing score
- equity: access and engagement split by region and age band
- capacity: completed sessions and clinician workload distribution
- access control: PostgreSQL roles, least-privilege grants, aggregate analyst view, clinician row-level security, and a role-aware SQL playground

## Limitations

The dataset excludes diagnosis, medication, free text, exact birth dates, addresses, and any real person. Associations are descriptive and should not be presented as causal or clinically validated.

`postgres_access_control.sql` is the production-oriented PostgreSQL design. The Streamlit role selector is an educational simulation, not an authentication system.

## Run

```bash
python generate_data.py
streamlit run app.py
```
