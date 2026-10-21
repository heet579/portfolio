# Mental Care Analytics — EDA and Data Quality

## Dataset and grain

- 1,200 synthetic patients; one row per patient.
- 2,100 referrals; one row per referral.
- 10,450 scheduled sessions; one row per session.
- All primary keys are unique and all tested foreign keys resolve.

## Descriptive findings

- Mean referral wait: **18.5 days**; median: **20 days**.
- Referrals within urgency-specific target: **79.3%**.
- Scheduled-session attendance rate: **89.4%**.
- Did-not-engage referrals: **8.0%**.

## Regional access profile

| Region | Referrals | Mean wait | Median wait |
|---|---:|---:|---:|
| Central | 733 | 18.58 | 20.00 |
| North | 449 | 18.32 | 19.00 |
| South | 541 | 18.94 | 20.00 |
| West | 377 | 18.09 | 20.00 |

## Quality assessment

- Completeness: required identifier, category, date, wait, and score fields are populated.
- Uniqueness: patient, referral, and session primary keys pass.
- Integrity: referral-to-patient and session-to-referral relationships pass.
- Validity: wait days are non-negative and wellbeing scores remain within 0–27.
- Privacy: data is deterministic and synthetic; no real patient attributes are present.

## Interpretation limits

This is service-operations EDA. The score is fictional, not diagnostic, and observed changes must not be interpreted as causal treatment effects.
