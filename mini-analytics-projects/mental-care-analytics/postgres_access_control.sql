-- PostgreSQL role and row-level-security design for the synthetic care model.
-- Passwords and user memberships must be provisioned outside source control.

CREATE ROLE care_admin NOLOGIN;
CREATE ROLE care_clinician NOLOGIN;
CREATE ROLE care_analyst NOLOGIN;
CREATE ROLE care_auditor NOLOGIN;

REVOKE ALL ON patients, clinicians, referrals, sessions FROM PUBLIC;
GRANT ALL ON patients, clinicians, referrals, sessions TO care_admin;
GRANT SELECT ON clinicians, referrals, sessions TO care_clinician;

CREATE VIEW analyst_service_metrics AS
SELECT p.region, p.age_band, r.urgency, r.presenting_need,
       COUNT(DISTINCT r.referral_id) AS referrals,
       AVG(r.wait_days) AS avg_wait_days,
       AVG(CASE WHEN s.attended THEN 1.0 ELSE 0.0 END) AS attendance_rate
FROM patients p
JOIN referrals r ON r.patient_id = p.patient_id
LEFT JOIN sessions s ON s.referral_id = r.referral_id
GROUP BY p.region, p.age_band, r.urgency, r.presenting_need;

GRANT SELECT ON analyst_service_metrics TO care_analyst;
GRANT SELECT ON analyst_service_metrics TO care_auditor;

ALTER TABLE referrals ENABLE ROW LEVEL SECURITY;
ALTER TABLE sessions ENABLE ROW LEVEL SECURITY;

-- The application sets app.clinician_id after authenticating the user.
CREATE POLICY clinician_referrals ON referrals
  FOR SELECT TO care_clinician
  USING (EXISTS (
    SELECT 1 FROM sessions s
    WHERE s.referral_id = referrals.referral_id
      AND s.clinician_id = current_setting('app.clinician_id', true)
  ));

CREATE POLICY clinician_sessions ON sessions
  FOR SELECT TO care_clinician
  USING (clinician_id = current_setting('app.clinician_id', true));

-- Analysts intentionally receive no direct grants on patient-level tables.
-- Auditors receive aggregate metrics and separate operational audit logs only.

